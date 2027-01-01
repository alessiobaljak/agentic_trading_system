"""Prova 014: conti delle letture scritte in REGOLE.md; salva serie, operazioni, per_coppia.csv, riassunto.json e il registro."""
from __future__ import annotations
import csv, json, sys, traceback
from multiprocessing import Pool
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_014 import motore

QUI = motore.__file__.rsplit("/", 1)[0]
G28 = PRINCIPALI + INCROCI
G20 = [c for c in TUTTE if c not in G28]
CAL = dati.calendario()


def una(coppia):
    ops, conta = motore.operazioni(coppia)
    return motore.valuta_in_giorni(coppia, ops), conta


def conto(ops, peso=0.5, tetto=4.0):
    """Quote in ordine di tempo, serie giornaliera (due varianti) ed esposizione per valuta."""
    ops = sorted(ops, key=lambda r: (r["entrata"], r["coppia"]))
    aperte, prese, i, massimo = [], [], 0, 0.0
    espo = {}
    while i < len(ops):
        t = ops[i]["entrata"]; j = i
        while j < len(ops) and ops[j]["entrata"] == t: j += 1
        aperte = [p for p in aperte if p["uscita"] >= t]
        spazio = tetto - sum(p["quota"] for p in aperte)
        q = min(peso, spazio / (j - i))
        if q > 1e-9:
            for r in ops[i:j]:
                p = dict(r, quota=q); aperte.append(p); prese.append(p)
            massimo = max(massimo, sum(p["quota"] for p in aperte))
            netti = {}
            for p in aperte:
                c = p["coppia"]; netti[c[:3]] = netti.get(c[:3], 0) + p["lato"] * p["quota"]; netti[c[3:]] = netti.get(c[3:], 0) - p["lato"] * p["quota"]
            for v, x in netti.items():
                a, b = espo.get(v, (0.0, 0.0)); espo[v] = (max(a, x), min(b, x))
        i = j
    serie, doppia = np.zeros(len(CAL)), np.zeros(len(CAL))
    for p in prese:
        for n, (d, x) in enumerate(p["pezzi"]):
            k = min(CAL.searchsorted(d), len(CAL) - 1)
            serie[k] += p["quota"] * x
            extra = p["differenza"] + p["diff_notizie"] if n == len(p["pezzi"]) - 1 else 0.0
            doppia[k] += p["quota"] * (x - extra)
    return prese, pd.Series(serie, CAL), pd.Series(doppia, CAL), massimo, espo


def lira(prese, serie):
    x = serie.copy()
    for p in prese:
        if p["coppia"] in ("USDTRY", "EURTRY") and p["lato"] == 1 and p["notti"]:
            for d, _ in p["pezzi"][:-1]:
                x.iloc[min(CAL.searchsorted(d), len(CAL) - 1)] -= p["quota"] * 0.20 / 360 * (3 if d.dayofweek == (3 if p["coppia"] == "USDTRY" else 2) else 1)
    return x


def riassunto(prese, serie, doppia, massimo, espo, e, e2):
    f = pd.DataFrame([{k: v for k, v in p.items() if k != "pezzi"} for p in prese])
    anni = serie.groupby(serie.index.year)
    per_anno = {}
    f["anno"] = pd.DatetimeIndex(f["entrata"]).year
    for a, s in anni:
        z = f[f.anno == a]
        per_anno[int(a)] = dict(rend=float((1 + s).prod() - 1), operazioni=len(z), lordo_medio=float(z.lordo.mean()), netto_medio=float(z.netto.mean()),
                                differenza=float((z.quota * z.differenza).sum()), scarto=float((z.quota * z.scarto).sum()),
                                notizie=float((z.quota * z.notizie).sum()), int_pagati=float((z.quota * z.interessi_pagati).sum()),
                                int_incassati=float((z.quota * z.interessi_incassati).sum()), segno_lordo=float((z.quota * z.lordo).sum()))
    coppie = (f.quota * f.netto).groupby(f.coppia).sum()
    valute = {v: float(coppie[[v in (c[:3], c[3:]) for c in coppie.index]].sum()) for v in sorted({c[i:i + 3] for c in coppie.index for i in (0, 3)})}
    ordinati = serie.sort_values(ascending=False)
    return dict(e, operazioni=len(f), per_anno_dett=per_anno, lordo_medio=float(f.lordo.mean()), netto_medio=float(f.netto.mean()),
                spese_medie=dict(differenza=float(f.differenza.mean()), scarto=float(f.scarto.mean()), notizie=float(f.notizie.mean()),
                                 int_pagati=float(f.interessi_pagati.mean()), int_incassati=float(f.interessi_incassati.mean())),
                protezione=float((f.motivo == "protezione").mean()), guadagnanti=float((f.netto > 0).mean()), ordini_con_notizia=float((f.notizie > 0).mean()),
                notturne=int((f.notti > 0).sum()), salti=int(f.salto.sum()), lunghe=int((f.lato == 1).sum()),
                netto_lunghe=float(f[f.lato == 1].netto.mean()), netto_corte=float(f[f.lato == -1].netto.mean()),
                somma_netto=float(serie.sum()), somma_lordo=float((f.quota * f.lordo).sum()), finale_dollari=float(10000 * (1 + serie).prod()),
                esposizione_massima=massimo, esposizione_valute={v: [round(a, 2), round(b, 2)] for v, (a, b) in sorted(espo.items())},
                per_coppia={c: float(v) for c, v in coppie.sort_values(ascending=False).items()}, per_valuta=valute,
                primi10_giorni=float(ordinati.iloc[:10].sum()), ultimi10_giorni=float(ordinati.iloc[-10:].sum()),
                giorni_brutti={d: float(serie.loc[d]) for d in ("2016-10-07", "2019-01-03", "2024-08-05")},
                doppia=dict(scritta=e2["scritta"], rendimento_annuo=e2["rendimento_annuo"], per_anno=e2["per_anno"]))


def registra(versione, gruppo, stato, e=None, operazioni=""):
    f = f"{QUI}/varianti.csv"
    try: open(f).close(); nuovo = False
    except FileNotFoundError: nuovo = True
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow("ora_utc versione gruppo stato operazioni sharpe t probabilita rendimento_annuo discesa anni_in_perdita esame".split())
        val = [operazioni] + ([round(e["sharpe"], 3), round(e["t_robusto"], 2), round(e["probabilita"], 3), round(e["rendimento_annuo"], 4),
                               round(e["discesa_max"], 4), " ".join(map(str, e["anni_in_perdita"])), e["scritta"]] if e else [])
        w.writerow([pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), versione, gruppo, stato] + val)


def scrivi_ops(prese, nome):
    col = "coppia lato entrata uscita motivo quota lordo differenza scarto notizie interessi_pagati interessi_incassati netto".split()
    f = pd.DataFrame(prese)[col]
    f.to_csv(f"{QUI}/operazioni_{nome}.csv.gz", index=False, float_format="%.7g")


def main():
    assert len(G28) == 28 and len(G20) == 20
    with Pool(2) as p: tutto = p.map(una, TUTTE, chunksize=1)
    ops = {v: [r for o, _ in tutto for r in o if r["versione"] == v] for v in motore.VERSIONI}
    conta = pd.DataFrame([c for _, k in tutto for c in k]); conta.to_csv(f"{QUI}/segnali.csv", index=False)
    letture = {"A": ("A", G28), "B": ("B", G28), "C": ("C", G28), "A20": ("A", G20), "A48": ("A", TUTTE)}
    conti = {n: conto([r for r in ops[v] if r["coppia"] in set(g)]) for n, (v, g) in letture.items()}
    sh = {n: esame.sharpe(c[1]) for n, c in conti.items()}
    versioni = {"A": [sh["A"], sh["B"], sh["C"]], "B": [sh["A"], sh["B"], sh["C"]], "C": [sh["A"], sh["B"], sh["C"]],
                "A20": [sh["A20"], sh["B"], sh["C"]], "A48": [sh["A48"], sh["B"], sh["C"]]}
    out = {}
    for n, (prese, serie, doppia, massimo, espo) in conti.items():
        e, e2 = esame.esame(serie, versioni[n]), esame.esame(doppia, versioni[n])
        out[n] = riassunto(prese, serie, doppia, massimo, espo, e, e2)
        out[n]["saltate_dal_tetto"] = sum(r["coppia"] in set(letture[n][1]) for r in ops[letture[n][0]]) - len(prese)
        serie.rename("netto").rename_axis("giorno").to_csv(f"{QUI}/serie_{n}.csv", float_format="%.10g")
        scrivi_ops(prese, n)
        registra(n, f"{len(letture[n][1])} coppie insieme", "calcolata" if n != "A48" else "calcolata, solo riportata", e, len(prese))
    e1 = esame.esame(conti["A20"][1], [sh["A20"]]); out["A20"]["con_una_versione"] = [e1["probabilita"], e1["scritta"]]
    l = lira(conti["A20"][0], conti["A20"][1]); el = esame.esame(l, versioni["A20"])
    out["A20"]["lira"] = [el["scritta"], el["rendimento_annuo"], float(conti["A20"][1].sum() - l.sum())]
    sole = {c: conto([r for r in ops["A"] if r["coppia"] == c], 1.0, 1.0) for c in TUTTE}
    sh48 = [esame.sharpe(sole[c][1]) for c in TUTTE]
    pd.DataFrame({c: sole[c][1] for c in TUTTE}).rename_axis("giorno").to_csv(f"{QUI}/serie_coppie_A.csv.gz", float_format="%.8g")
    righe = []
    for c in TUTTE:
        prese, serie = sole[c][0], sole[c][1]
        e = esame.esame(serie, sh48)
        righe.append(dict(coppia=c, operazioni=len(prese), lordo_medio=np.mean([r["lordo"] for r in prese]) if prese else np.nan,
                          netto_medio=np.mean([r["netto"] for r in prese]) if prese else np.nan, rendimento_annuo=e["rendimento_annuo"],
                          discesa=e["discesa_max"], anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])), sharpe=e["sharpe"], t=e["t_robusto"],
                          probabilita=e["probabilita"], passa="passa" if e["passa"] else "no"))
        registra("A", f"{c} da sola", "calcolata", e, len(prese))
    pd.DataFrame(righe).to_csv(f"{QUI}/per_coppia.csv", index=False, float_format="%.6g")
    json.dump(out, open(f"{QUI}/riassunto.json", "w"), indent=1)


if __name__ == "__main__":
    try: main()
    except Exception as err:
        registra("tutte", "-", "interrotta da un errore: " + repr(err)[:200]); traceback.print_exc(); sys.exit(1)
