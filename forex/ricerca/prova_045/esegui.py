"""Prova 045: calcolo intero. Scrive serie, operazioni, per_coppia, varianti e un riassunto di numeri (riassunto.json) nella cartella."""
from calcolo import *
import gc, json, time
from forex.ricerca.esame import esame, sharpe

ANNI = N / 260
ev = eventi_forti()
r = rendimenti()
VERS = {v: pesi_coppie(pesi_valute(r, v)) for v in "ABC"}
LETT = pesi_lettura(r)
info = {}
for c in sorted(set(LETT) | {c for p in VERS.values() for c in p}):
    info[c] = prepara(c, ev)
    dati._giorni.cache_clear() if len(info) % 10 == 0 else None
    gc.collect()


def voci(z: dict, dove=None) -> dict:
    """Medie l'anno, in frazione del conto della sera prima."""
    f = lambda a: float((a.sum(axis=1) / z["Eprima"]).sum() / ANNI)
    n = z["notte"]
    return dict(prima_delle_spese=f(z["lordo_vecchio"] + z["lordo_nuovo"]), differenza=f(z["differenza"]), scarto=f(z["scarto"]),
                interessi_incassati=f(np.clip(n, 0, None)), interessi_pagati=f(np.clip(n, None, 0)), netto=float(z["netto"].sum() / ANNI))


def contributi(z):
    return (z["lordo_vecchio"] + z["lordo_nuovo"] - z["differenza"] - z["scarto"] + z["notte"]) / z["Eprima"][:, None]


def serie(x):
    return pd.Series(x, index=CAL)


sim = {v: simula(info, VERS[v]) for v in "ABC"}
sharpe_v = [sharpe(sim[v]["netto"]) for v in "ABC"]
ris = {"versioni": {}}
righe_varianti = []
for v, z in sim.items():
    x = serie(z["netto"]); e = esame(x, sharpe_v)
    x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10f")
    t = operazioni(info, z)
    t.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f")
    wv = pesi_valute(r, v)
    segni = np.sign(wv)
    cambi = sum(int(((segni == s) != (segni.shift(1) == s)).iloc[1:].to_numpy().sum()) for s in (1, -1)) / 9
    n = z["notte"]
    z2 = simula(info, VERS[v], doppia=2.0); e2 = esame(serie(z2["netto"]), sharpe_v)
    tot = (z["lordo_vecchio"] + z["lordo_nuovo"] - z["differenza"] - z["scarto"] + z["notte"]).sum(axis=0)
    netto_dollari = float(tot.sum())
    pos = sum(np.abs(z["q"][:, j]) * info[c]["mark"] * info[c]["prima"] for j, c in enumerate(z["nomi"]))
    contr = contributi(z)
    coppie = {c: dict(netto_anno=float(contr[:, j].sum() / ANNI), quota=float(tot[j] / netto_dollari), lordo_anno=float(((z["lordo_vecchio"] + z["lordo_nuovo"])[:, j] / z["Eprima"]).sum() / ANNI),
                      interessi_anno=float((n[:, j] / z["Eprima"]).sum() / ANNI)) for j, c in enumerate(z["nomi"])}
    voce = voci(z)
    lordo_serie = serie((z["lordo_vecchio"] + z["lordo_nuovo"]).sum(axis=1) / z["Eprima"])
    ris["versioni"][v] = dict(esame=e, voci=voce, differenza_doppia=dict(scritta=e2["scritta"], rendimento_annuo=e2["rendimento_annuo"]), coppie=coppie,
                              finale=float(z["finale"]), netto_dollari=netto_dollari, operazioni=len(t), ordini=int((np.abs(z["q"] - z["q_vecchia"]) > 0).sum()),
                              cambi_di_posto_anno=cambi, media_lordo=float(t.lordo.mean()), media_netto=float(t.netto.mean()), vinte=float((t.netto > 0).mean()),
                              lati={str(k): [len(g), float(g.lordo.mean()), float(g.netto.mean())] for k, g in t.groupby("lato")},
                              lordo_per_anno={int(a): float(b) for a, b in lordo_serie.groupby(CAL.year).sum().items()},
                              interessi_per_anno={int(a): float(b) for a, b in serie(n.sum(axis=1) / z["Eprima"]).groupby(CAL.year).sum().items()},
                              giorni={g: float(x.get(pd.Timestamp(g), np.nan)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
                              posizioni_massime=float((pos / z["Eprima"]).max()))
    if v == "A":
        pd.DataFrame(contr, index=CAL, columns=z["nomi"]).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.10f")

# lettura per coppia: ognuna con un conto suo, 1 volta il conto
lett = {c: simula(info, {c: LETT[c]}) for c in sorted(LETT)}
sharpe_c = [sharpe(z["netto"]) for z in lett.values()]
righe = []
for c, z in lett.items():
    e = esame(serie(z["netto"]), sharpe_c); t = operazioni(info, z); vv = voci(z)
    riga = dict(coppia=c, esame=e["scritta"], passa=e["passa"], rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"], t_robusto=e["t_robusto"], probabilita=e["probabilita"],
                discesa_max=e["discesa_max"], anni_in_perdita=len(e["anni_in_perdita"]), mesi_in_guadagno=e["mesi_in_guadagno"], operazioni=len(t), **vv)
    if c in ("USDTRY", "EURTRY"):
        zl = simula(info, {c: LETT[c]}, lira=True); el = esame(serie(zl["netto"]), sharpe_c)
        riga.update(lira_rendimento_annuo=el["rendimento_annuo"], lira_esame=el["scritta"])
    for a in range(2016, 2025): riga[f"anno_{a}"] = e["per_anno"][a]
    righe.append(riga)
pc = pd.DataFrame(righe).sort_values("rendimento_annuo", ascending=False)
pc.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
pd.DataFrame({c: z["netto"] for c, z in lett.items()}, index=CAL).rename_axis("giorno").to_csv(QUI / "serie_coppie_lettura.csv.gz", float_format="%.8f")

# quante coppie senza prezzo al primo giorno, ripieghi, casi di notizia forte
ris["dati"] = dict(
    rinvii={c: int(sum(1 for k, m in enumerate(MESI) if x["giorno"][k] >= 0 and CAL[x["giorno"][k]] != CAL[(CAL.year == m.year) & (CAL.month == m.month)][0])) for c, x in info.items()},
    mesi_senza={c: int((x["giorno"] < 0).sum()) for c, x in info.items() if (x["giorno"] < 0).any()},
    forti=int(sum(x["forti"].sum() for x in info.values())), ripieghi={c: x["ripiego"] for c, x in info.items() if x["ripiego"]})

# perdita peggiore dentro il giorno, una coppia alla volta
del lett
griglia = pd.date_range("2016-01-01", "2024-12-31 23:59", freq="min")
g = (griglia.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
idx = np.minimum(CAL.searchsorted(g), N - 1).astype(np.int32)
del g
somma = {v: np.zeros(len(griglia)) for v in "ABC"}
for c in sorted({c for p in VERS.values() for c in p}):
    x = info[c]
    p = dati.minuti(c)["c"].reindex(griglia, method="ffill").bfill().to_numpy()
    pp = np.r_[x["mark"][0], x["mark"][:-1]][idx]; conv = x["prima"][idx]; pt = np.full(N, np.nan); tempo = np.full(N, np.iinfo(np.int64).max)
    for k in range(S):
        if x["giorno"][k] >= 0:
            pt[x["giorno"][k]] = x["prezzo"][k]; tempo[x["giorno"][k]] = x["istante"][k].as_unit("ns").value
    dopo = griglia.as_unit("ns").asi8 >= tempo[idx]
    for v, z in sim.items():
        if c not in z["nomi"]: continue
        j = z["nomi"].index(c)
        qv, qn = z["q_vecchia"][:, j][idx], z["q"][:, j][idx]
        spesa = (z["differenza"][:, j] + z["scarto"][:, j])[idx]
        somma[v] += np.where(dopo, (qv * (pt[idx] - pp) + qn * (p - pt[idx])) * conv - spesa, qv * (p - pp) * conv)
    del p, pp, conv, dopo
    gc.collect()
for v, z in sim.items():
    y = somma[v] / z["Eprima"][idx]; a = int(np.argmin(y))
    ris["versioni"][v]["peggiore_nel_giorno"] = [float(y[a]), str(CAL[idx[a]].date())]

ora = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
for v in "ABC":
    d = ris["versioni"][v]; e = d["esame"]
    righe_varianti.append(dict(ora=ora, versione=v, esame=e["scritta"], rendimento_annuo=round(e["rendimento_annuo"], 6), sharpe=round(e["sharpe"], 4), t_robusto=round(e["t_robusto"], 3),
                               probabilita=round(e["probabilita"], 4), discesa_max=round(e["discesa_max"], 4), operazioni=d["operazioni"]))
migliore = pc.iloc[0]
righe_varianti.append(dict(ora=ora, versione="lettura per coppia (42, non decide per il gruppo)", esame=f"{int(pc.passa.sum())} coppie su {len(pc)} passano", rendimento_annuo=round(float(pc.rendimento_annuo.median()), 6),
                           sharpe=round(float(pc.sharpe.median()), 4), operazioni=int(pc.operazioni.sum())))
f = QUI / "varianti.csv"
pd.DataFrame(righe_varianti).to_csv(f, mode="a", header=not f.exists(), index=False)
(QUI / "riassunto.json").write_text(json.dumps(ris, indent=1, default=str))
print("fatto")
