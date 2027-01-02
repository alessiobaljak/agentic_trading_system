"""Prova 074: serie, esame, tabelle e registro delle varianti, dalle operazioni già calcolate."""
from comune import DAT, QUI, GRUPPO, VERSIONI, QUOTA, TUTTE, dati
from forex.ricerca import esame as E
import json
import numpy as np
import pandas as pd

ops = pd.read_parquet(DAT / "operazioni_intere.parquet")
percorsi = pd.read_pickle(DAT / "percorsi.pkl")
cal = dati.calendario()
ops["g"] = cal[np.minimum(cal.searchsorted(ops["giorno"]), len(cal) - 1)]


def serie(x: pd.DataFrame, colonna="netto", quota=QUOTA) -> pd.Series:
    return (quota * x.groupby("g")[colonna].sum()).reindex(cal, fill_value=0.0)


gr = {v: ops[(ops.versione == v) & ops.coppia.isin(GRUPPO)] for v in VERSIONI}
S = {v: serie(gr[v]) for v in VERSIONI}
sh = [E.sharpe(S[v]) for v in VERSIONI]
out = {"versioni": {}}
for v in VERSIONI:
    x, s = gr[v], S[v]
    e = E.esame(s, sh)
    anni = s.index.year
    somma_op = lambda col: float((QUOTA * x[col]).sum())
    notti_p, notti_i = float((QUOTA * x.notti.clip(upper=0)).sum()), float((QUOTA * x.notti.clip(lower=0)).sum())
    e.update(operazioni=len(x), mattine=int(x["T"].nunique()), anni_op={int(a): int(n) for a, n in x.groupby(x["T"].dt.year).size().items()},
             somma_anno={int(a): float(z) for a, z in s.groupby(anni).sum().items()},
             media_lordo=float(x.lordo.mean()), media_mezzo=float(x.lordo_mezzo.mean()), media_netto=float(x.netto.mean()),
             vinte=float((x.netto > 0).mean()), spesa_differenza=somma_op("de"), spesa_scarto=float((QUOTA * (x.se + x.su)).sum()),
             notti_pagate=notti_p, notti_incassate=notti_i, slittate=int(x.slittata.sum()), slittate_netto=float((QUOTA * x[x.slittata].netto).sum()),
             forti=int(x.forte.sum()), banche=int(x.banca.sum()), totale=float(s.sum()),
             migliori5=[float(z) for z in s.sort_values(ascending=False).head(5)],
             migliori5_date=[str(d.date()) for d in s.sort_values(ascending=False).head(5).index],
             peggiori5=[float(z) for z in s.sort_values().head(5)], peggiori5_date=[str(d.date()) for d in s.sort_values().head(5).index],
             massimo_posizioni=int(x.groupby("T").size().max()) if len(x) else 0,
             poche_presenze=int((x.presenti < 30).sum()))
    for nome, col in (("doppia", "netto_doppia"), ("tre", "netto_tre"), ("lira", "netto_lira")):
        s2 = serie(x, col)
        e2 = E.esame(s2, sh)
        e[nome] = {k: e2[k] for k in ("rendimento_annuo", "t_robusto", "anni_in_perdita", "discesa_max")} | {"media": float(x[col].mean())}
    e["per_coppia_nel_gruppo"] = {c: {"op": int((x.coppia == c).sum()), "somma": float((QUOTA * x[x.coppia == c].netto).sum()),
                                      "lordo": float(x[x.coppia == c].lordo.mean()), "netto": float(x[x.coppia == c].netto.mean()),
                                      "diff": float(x[x.coppia == c].de.mean())} for c in GRUPPO}
    # perdita peggiore dentro la mattina, minuto per minuto
    peggio = []
    for T, y in x.groupby("T"):
        lunga = max(int(r.tu - (r.te)) + 10 for r in y.itertuples()) + 10
        inizio = int(min(y.te))
        fine = int(max(y.tu))
        tot = np.zeros(fine - inizio + 1)
        u0 = int((pd.Timestamp(T) - pd.Timedelta(hours=1)).value // 60_000_000_000)
        for r in y.itertuples():
            mm, val = percorsi[(v, r.coppia, pd.Timestamp(T))]
            riga = np.full(len(tot), np.nan)
            riga[np.clip(mm + u0 - inizio, 0, len(tot) - 1)] = val
            a, b = int(r.te) - inizio, int(r.tu) - inizio
            riga[a:b] = pd.Series(riga[a:b]).ffill().to_numpy()
            riga[:a] = 0.0
            riga[b:] = r.netto
            tot += QUOTA * np.nan_to_num(riga)
        peggio.append((float(tot.min()), str(pd.Timestamp(T).date()), len(y)))
    e["peggio_dentro"] = sorted(peggio)[:5]
    giorni = {}
    for g in ("2016-06-24", "2016-10-07", "2019-01-03", "2020-03-09", "2024-08-05"):
        t = pd.Timestamp(g)
        dentro = [p for p in peggio if p[1] == g]
        giorni[g] = {"netto": float(s.loc[t]), "coppie": sorted(x[x.g == t].coppia), "dentro": dentro[0][0] if dentro else 0.0}
    e["giorni"] = giorni
    out["versioni"][v] = e
    s.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.8f")
    y = ops[ops.versione == v].sort_values(["T", "coppia"])
    pd.DataFrame({"mattina_tokyo": y["T"].dt.date, "entrata_utc": pd.DatetimeIndex(y.te.to_numpy().astype("datetime64[m]").astype("datetime64[ns]")),
                  "uscita_utc": pd.DatetimeIndex(y.tu.to_numpy().astype("datetime64[m]").astype("datetime64[ns]")), "coppia": y.coppia,
                  "nel_gruppo": y.coppia.isin(GRUPPO).astype(int), "lato": 1, "lordo": y.lordo.round(7), "netto": y.netto.round(7)}
                 ).to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})

# coppie da sole (quota 1), tutte le 48, probabilità contando 48
righe, colonne = [], {}
for v in VERSIONI:
    sole = {c: serie(ops[(ops.versione == v) & (ops.coppia == c)], quota=1.0) for c in TUTTE}
    shc = [E.sharpe(sole[c]) for c in TUTTE]
    for c in TUTTE:
        x = ops[(ops.versione == v) & (ops.coppia == c)]
        e = E.esame(sole[c], shc)
        righe.append({"versione": v, "coppia": c, "nel_gruppo": int(c in GRUPPO), "operazioni": len(x),
                      "rendimento_annuo": e["rendimento_annuo"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"], "probabilita": e["probabilita"],
                      "discesa_max": e["discesa_max"], "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])), "passa": int(e["passa"]),
                      "media_lordo": x.lordo.mean(), "media_netto": x.netto.mean()})
        if v == "A":
            colonne[c] = sole[c]
per = pd.DataFrame(righe)
per.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
pd.DataFrame(colonne).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8f", compression={"method": "gzip", "mtime": 0})

# gruppi di controllo e lunedì / dopo festa
a = ops[ops.versione == "A"]
yen = [c for c in TUTTE if "JPY" in c]
for nome, cc in (("altre_yen", [c for c in yen if c not in GRUPPO]), ("senza_yen", [c for c in TUTTE if c not in yen])):
    x = a[a.coppia.isin(cc)]
    p = per[(per.versione == "A") & per.coppia.isin(cc)]
    out[nome] = {"coppie": len(cc), "op": len(x), "lordo": float(x.lordo.mean()), "mezzo": float(x.lordo_mezzo.mean()), "netto": float(x.netto.mean()),
                 "positive": int((p.rendimento_annuo > 0).sum())}

FESTE = """2016: 0111 0211 0321 0429 0503 0504 0505 0718 0811 0919 0922 1010 1103 1123 1223
2017: 0102 0109 0320 0503 0504 0505 0717 0811 0918 1009 1103 1123
2018: 0108 0212 0321 0430 0503 0504 0716 0917 0924 1008 1123 1224
2019: 0114 0211 0321 0429 0430 0501 0502 0503 0506 0715 0812 0916 0923 1014 1022 1104
2020: 0113 0211 0224 0320 0429 0504 0505 0506 0723 0724 0810 0921 0922 1103 1123
2021: 0111 0211 0223 0429 0503 0504 0505 0722 0723 0809 0920 0923 1103 1123
2022: 0110 0211 0223 0321 0429 0503 0504 0505 0718 0811 0919 0923 1010 1103 1123
2023: 0109 0223 0321 0503 0504 0505 0717 0811 0918 1009 1103 1123
2024: 0108 0212 0223 0320 0429 0503 0506 0715 0812 0916 0923 1014 1104"""
feste = {pd.Timestamp(f"{r[:4]}-{d[:2]}-{d[2:]}") for r in FESTE.splitlines() for d in r.split()[1:]}
feste |= {pd.Timestamp(f"{y}-{md}") for y in range(2016, 2025) for md in ("01-01", "01-02", "01-03", "12-31")}
feriali = pd.bdate_range("2015-12-28", "2024-12-31")
dopo = {b for p, b in zip(feriali[:-1], feriali[1:]) if p in feste and b not in feste}
for v in VERSIONI:
    x = gr[v]
    lun = x["T"].dt.dayofweek == 0
    df = x["T"].isin(dopo)
    fe = x["T"].isin(feste)
    out["versioni"][v]["fette"] = {n: {"op": int(m.sum()), "lordo": float(x[m].lordo.mean()), "netto": float(x[m].netto.mean()), "somma": float((QUOTA * x[m].netto).sum())}
                                   for n, m in (("lunedi_o_dopo_festa", lun | df), ("altri", ~(lun | df)), ("lunedi", lun), ("dopo_festa", df), ("festa_stessa", fe))}

# dati: presenze e differenze al minuto del segnale e dell'entrata
tutte_m = pd.concat([pd.read_parquet(DAT / "mattine" / f"{c}.parquet").assign(coppia=c) for c in GRUPPO])
con = tutte_m[tutte_m.adesso.notna()]
out["presenze"] = {"mattine_con_prezzo": len(con), "sotto_30": int((con.presenti_ora_prima < 30).sum())}
x = gr["A"]
inv = x["T"].dt.month.isin([12, 1, 2])
out["differenze_segnale_entrata"] = {c: [float(x[x.coppia == c].d_segnale.median()), float(x[x.coppia == c].de.median())] for c in GRUPPO}
json.dump(out, open(DAT / "esiti.json", "w"), indent=1, default=str)

reg = QUI / "varianti.csv"
adesso = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%MZ")
nuove = pd.DataFrame([{"ora": adesso, "versione": v, "soglia_sigma": VERSIONI[v][0], "uscita_tokyo": f"{VERSIONI[v][1]}:00", "fissata": int(v == "A"),
                       "operazioni": e["operazioni"], "rendimento_annuo": round(e["rendimento_annuo"], 6), "discesa_max": round(e["discesa_max"], 6),
                       "sharpe": round(e["sharpe"], 4), "t_robusto": round(e["t_robusto"], 4), "probabilita": round(e["probabilita"], 4),
                       "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])), "esame": e["scritta"]} for v, e in out["versioni"].items()])
nuove.to_csv(reg, mode="a", header=not reg.exists(), index=False)
for v, e in out["versioni"].items():
    print(v, e["scritta"], f"op {e['operazioni']} rend {e['rendimento_annuo'] * 100:.2f}% sh {e['sharpe']:.2f} disc {e['discesa_max'] * 100:.2f}%")
