"""Secondo passo: esecuzione delle tre versioni, gruppi, coppie da sole, esame e file."""
import json, pickle
from collections import Counter
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame as E
from forex.ricerca.coppie import TUTTE
from forex.ricerca.vault import controlla_serie
from forex.ricerca.prova_048.motore import *

D = pickle.load(open(TMP / "segnali.pkl", "rb"))
F, S = D["F"], D["S"]
CAL = dati.calendario()
NOMI = {"A": "15", "B": "15", "C": "60"}


def cambi(valuta, g):
    if valuta == "USD": return 1.0
    c = valuta + "USD" if valuta + "USD" in TUTTE else "USD" + valuta
    i = np.searchsorted(F[c]["giorni"], g) - 1
    while not F[c]["valido"][i]: i -= 1
    v = F[c]["chiude"][i]
    return v if c.startswith(valuta) else 1 / v


def dentro(s):
    d = data_di(s["giorno"]); return d >= pd.Timestamp("2016-01-01") or (d.year == 2015 and d.month == 1)


def esegui():
    T = {(v, k): [] for v in NOMI for k in (1.0, 2.0)}; saltati = {v: Counter() for v in NOMI}
    for p in TUTTE:
        Px = Prezzi(p)
        for v, nome in NOMI.items():
            for s in S[nome]:
                if (s["y"] if v == "B" else s["x"]) != p or not dentro(s): continue
                lato = s["lato"] * (s["s"] if v == "B" else 1)
                for k in (1.0, 2.0):
                    r = simula(Px, F[p], s, lato, k, cambi)
                    if isinstance(r, str):
                        if k == 1.0: saltati[v][(r, data_di(s["giorno"]).year)] += 1
                        continue
                    r.update(x=s["x"], y=s["y"], s=s["s"])
                    if k == 2.0: r.pop("minuti"); r.pop("peggiore")
                    T[(v, k)].append(r)
        del Px
    for t in T.values(): t.sort(key=lambda r: (r["T_in"], r["coppia"], r["x"]))
    return T, saltati


def unici(trades):
    """Una sola richiesta per coppia scambiata e giorno (conta solo in B)."""
    visti, out = set(), []
    for r in trades:
        k = (r["coppia"], r["giorno"])
        if k not in visti: visti.add(k); out.append(r)
    return out


def limite(trades):
    aperte, out, fuori = [], [], []
    for r in trades:
        aperte = [a for a in aperte if a["T_out"] > r["T_in"]]
        if sum(a["peso"] for a in aperte) + r["peso"] > 5 + 1e-12: fuori.append(r); continue
        aperte.append(r); out.append(r)
    return out, fuori


def giorno_cal(g):
    i = CAL.searchsorted(data_di(g)); return min(i, len(CAL) - 1)


def pezzi(r):
    """Il guadagno dell'operazione diviso per giorno di scambio (posizioni valutate alle 17:00)."""
    if not r["per_notte"]: return [(r["giorno"], r["netto"])]
    out, prima = [], 0.0
    for g, m in r["marche"]: out.append((g, m - prima)); prima = m
    out.append((int(r["T_out"] // 1440), r["netto_prezzo"] - prima))
    return out + list(r["per_notte"])


def serie(trades, peso=None, campo=None):
    x = np.zeros(len(CAL))
    for r in trades:
        w = r["peso"] if peso is None else peso
        if campo: x[giorno_cal(r["giorno"])] += w * r[campo]
        else:
            for g, val in pezzi(r): x[giorno_cal(g)] += w * val
    return pd.Series(x, index=CAL)


def annuo(x):
    return float(np.prod(1 + x.to_numpy()) ** (260 / len(x)) - 1)


def dentro_il_giorno(trades):
    per = {}
    for r in trades: per.setdefault(r["giorno"], []).append(r)
    peggio, quando = 0.0, None
    for g, rr in per.items():
        a = np.zeros(1440)
        for r in rr:
            m, val = r["minuti"], r["peggiore"]; inizio, fine = int(m[0]), int(m[-1])
            if fine < inizio: inizio, fine, m, val = inizio, 1439, m[:1], val[:1]
            griglia = val[np.searchsorted(m, np.arange(inizio, fine + 1), side="right") - 1]
            a[inizio:fine] += r["peso"] * griglia[:-1]
            a[fine:] += r["peso"] * r["netto"]
        if a.min() < peggio: peggio, quando = float(a.min()), str(data_di(g).date())
    return peggio, quando


def esposizione(trades):
    aperte, massimi = [], {}
    for r in trades:
        aperte = [a for a in aperte if a["T_out"] > r["T_in"]] + [r]
        netta = Counter()
        for a in aperte:
            netta[a["coppia"][:3]] += a["lato"] * a["peso"]; netta[a["coppia"][3:]] -= a["lato"] * a["peso"]
        for v, q in netta.items(): massimi[(v, r["giorno"])] = max(massimi.get((v, r["giorno"]), 0), abs(q))
    out = {}
    for (v, g), q in massimi.items(): out.setdefault(v, []).append(q)
    ng = len({r["giorno"] for r in trades})
    return {v: (round(max(q), 2), round(sum(q) / ng, 3)) for v, q in sorted(out.items())}


def lorda_somma(trades, chiave):
    return float(sum(r["peso"] * r[chiave] for r in trades))


def analisi(v, trades, doppie, nomi):
    lista = [r for r in trades if r["x"] in nomi and data_di(r["giorno"]).year >= 2016]
    base = unici(lista); presi, fuori = limite(base)
    x = serie(presi); controlla_serie(x)
    net = np.array([r["netto"] for r in presi]); lor = np.array([r["lordo"] for r in presi]); dist = np.array([r["dist"] for r in presi])
    per_valuta, per_coppia = Counter(), Counter()
    for r in presi:
        q = r["peso"] * r["netto"]; per_coppia[r["coppia"]] += q; per_valuta[r["coppia"][:3]] += q; per_valuta[r["coppia"][3:]] += q
    d2, _ = limite(unici([r for r in doppie if r["x"] in nomi and data_di(r["giorno"]).year >= 2016])); x2 = serie(d2)
    conto = (1 + x).cumprod()
    ogni_anno = {}
    for a in range(2016, 2025):
        rr = [r for r in presi if data_di(r["giorno"]).year == a]
        ogni_anno[a] = dict(operazioni=len(rr), netto=float((1 + x[x.index.year == a]).prod() - 1), lordo_somma=lorda_somma(rr, "lordo"),
                            differenza=lorda_somma(rr, "costo_differenza"), scarto=lorda_somma(rr, "costo_scarto"),
                            interessi_pagati=float(sum(r["peso"] * min(r["interessi"], 0) for r in rr)),
                            interessi_incassati=float(sum(r["peso"] * max(r["interessi"], 0) for r in rr)))
    aperto = []
    ev = sorted([(r["T_in"], r["peso"]) for r in presi] + [(r["T_out"], -r["peso"]) for r in presi], key=lambda z: (z[0], z[1]))
    s = 0.0; leva = 0.0
    for _, w in ev: s += w; leva = max(leva, s)
    lira = [r for r in presi if r["coppia"] in ("USDTRY", "EURTRY") and r["lato"] > 0 and r["per_notte"]]
    return x, presi, dict(
        operazioni=len(presi), saltate_limite=len(fuori), richieste_doppie=len(lista) - len(base), rendimento_annuo=annuo(x), lordo_annuo=annuo(serie(presi, campo="lordo")),
        mesi=E.mesi_in_guadagno(x), discesa=float((conto / np.maximum(1, conto.cummax()) - 1).min()), finale_dollari=float(10000 * conto.iloc[-1]),
        sharpe=E.sharpe(x), doppia_annuo=annuo(x2), doppia_sharpe=E.sharpe(x2),
        media_netto=float(net.mean()), media_lordo=float(lor.mean()), media_netto_rischio=float((net / dist).mean()), media_lordo_rischio=float((lor / dist).mean()),
        distanza_mediana=float(np.median(dist)), peso_mediano=float(np.median([r["peso"] for r in presi])),
        al_tetto_peso=int(sum(r["peso"] >= 0.5 - 1e-12 for r in presi)),
        motivi=dict(Counter(r["motivo"] for r in presi)), in_guadagno=float((net > 0).mean()), notti=int(sum(bool(r["per_notte"]) for r in presi)),
        lira_notti=len(lira), lira_extra=float(sum(r["peso"] * 0.20 / 360 * len(r["per_notte"]) for r in lira)),
        compra=dict(n=sum(r["lato"] > 0 for r in presi), netto=float(sum(r["peso"] * r["netto"] for r in presi if r["lato"] > 0))),
        vende=dict(n=sum(r["lato"] < 0 for r in presi), netto=float(sum(r["peso"] * r["netto"] for r in presi if r["lato"] < 0))),
        leva_massima=leva, peggiore_dentro=dentro_il_giorno(presi), esposizione=esposizione(presi),
        giorni={g: float(x.get(pd.Timestamp(g), 0)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
        somma_netto=float(x.sum()), per_valuta=dict(per_valuta), per_coppia=dict(per_coppia), per_anno=ogni_anno)


T, saltati = esegui()
R = {}; X28 = {}
for v in NOMI:
    for g, nomi in (("28", GRUPPO), ("altre", ALTRE), ("48", TUTTE)):
        x, presi, R[(v, g)] = analisi(v, T[(v, 1.0)], T[(v, 2.0)], set(nomi))
        if g == "28": X28[v] = x
sharpe3 = [R[(v, "28")]["sharpe"] for v in NOMI]
for v in NOMI:
    for g in ("28", "altre", "48"):
        x = X28[v] if g == "28" else None
        if x is None:
            base = unici([r for r in T[(v, 1.0)] if r["x"] in set(ALTRE if g == "altre" else TUTTE) and data_di(r["giorno"]).year >= 2016])
            x = serie(limite(base)[0])
        e = E.esame(x, sharpe3); R[(v, g)]["esame"] = e
    # 15 gennaio 2015, conto a parte
    r15 = [r for r in T[(v, 1.0)] if r["x"] in GRUPPO and data_di(r["giorno"]) == pd.Timestamp("2015-01-15")]
    pr, _ = limite(unici(r15))
    R[(v, "28")]["gen2015"] = dict(operazioni=len(pr), netto=float(sum(r["peso"] * r["netto"] for r in pr)), franco=sum("CHF" in r["coppia"] for r in pr))
# coppie da sole
righe = []; SC = {}
for v in NOMI:
    base = unici([r for r in T[(v, 1.0)] if data_di(r["giorno"]).year >= 2016])
    per = {c: [r for r in base if r["coppia"] == c] for c in TUTTE}
    xs = {c: serie(per[c], peso=1.0) for c in TUTTE}
    sh = [E.sharpe(xs[c]) for c in TUTTE]
    if v == "A": SC = xs
    for c in TUTTE:
        e = E.esame(xs[c], sh); rr = per[c]
        righe.append(dict(versione=v, coppia=c, operazioni=len(rr), rendimento_annuo=e["rendimento_annuo"], netto_somma=float(xs[c].sum()), sharpe=e["sharpe"],
                          t_robusto=e["t_robusto"], probabilita=e["probabilita"], passa=e["passa"], discesa=e["discesa_max"], anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])),
                          media_netto=float(np.mean([r["netto"] for r in rr])) if rr else 0.0, media_lordo=float(np.mean([r["lordo"] for r in rr])) if rr else 0.0))
pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.8g")
for v in NOMI:
    controlla_serie(X28[v]); X28[v].rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10g")
    base = unici([r for r in T[(v, 1.0)] if data_di(r["giorno"]).year >= 2016])
    presi28 = {id(r) for r in limite(unici([r for r in base if r["x"] in GRUPPO]))[0]}
    ora = lambda t: (EPOCA + pd.Timedelta(minutes=t) - pd.Timedelta(hours=7)).strftime("%Y-%m-%d %H:%M")
    pd.DataFrame([dict(entrata_new_york=ora(r["T_in"]), uscita_new_york=ora(r["T_out"]), coppia=r["coppia"], coppia_del_segnale=r["x"], lato=r["lato"], peso=r["peso"],
                       motivo=r["motivo"], lordo=r["lordo"], differenza=r["costo_differenza"], scarto=r["costo_scarto"], interessi=r["interessi"], netto=r["netto"],
                       nel_gruppo_28=int(id(r) in presi28)) for r in base]).to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8g")
pd.DataFrame(SC).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8g")
conta = {v: {f"{m} {a}": n for (m, a), n in saltati[v].items() if a >= 2016} for v in NOMI}
conta_seg = {k: {f"{m} {a}": n for (m, a), n in d.items() if a >= 2016} for k, d in D["conta"].items()}
json.dump(dict(gruppi={f"{v} {g}": r for (v, g), r in R.items()}, saltati=conta, saltati_segnali=conta_seg), open(QUI / "risultati.json", "w"), indent=1, default=float)
ora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
f = QUI / "varianti.csv"; nuovo = not f.exists()
with open(f, "a") as out:
    if nuovo: out.write("ora_utc,versione,stato,gruppo,operazioni,rendimento_annuo,sharpe,t_robusto,probabilita,discesa,esame\n")
    for v in NOMI:
        r = R[(v, "28")]; e = r["esame"]
        out.write(f"{ora},{v},eseguita,28,{r['operazioni']},{r['rendimento_annuo']:.6f},{e['sharpe']:.4f},{e['t_robusto']:.4f},{e['probabilita']:.4f},{r['discesa']:.6f},\"{e['scritta']}\"\n")
for v in NOMI:
    r = R[(v, "28")]
    print(v, r["operazioni"], f"annuo {r['rendimento_annuo']:.4f} lordo {r['lordo_annuo']:.4f} sharpe {r['sharpe']:.2f}", r["esame"]["scritta"])
