"""Prova 268 (DUECENTOSESSANTOTTESIMA.md, regole aa5c141): la regola delle compagne della 224 per le candidate 264 A e 264 B.
Riusa il codice della 224 senza cambiare i criteri. Solo 2021-2024 (dal 4 gennaio 2021 al 23 dicembre 2024); periodo chiuso non aperto.
Uso (dalla radice):  python3 -m research.programma7.duecentosessantottesima
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma7 import duecentoventiquattresima as p224
from research.programma7.duecentoventiquattresima import (LUNEDI, PESO, GIRI, SEME, sharpe, disc, comp, anni_neg, serie_del,
                                                          riferimento_g1, quota)
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosessantottesima"
ID = "duecentosessantottesima"


def caso(b: np.ndarray, c: np.ndarray, sb: float, peso: float, vero: float):
    rng = np.random.default_rng(SEME)
    g = np.array([sharpe(peso * b + (1 - peso) * rng.permutation(c)) - sb for _ in range(GIRI)])
    return float(np.percentile(g, 95)), float((g < vero).mean()), float(g.mean())


def main() -> int:
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    nuove = ast.serie_nuove()
    f5 = pd.read_csv(QUI.parent / "programma6" / "risultati_ventiquattresima" / "settimane_F5.csv.gz", index_col=0)["netto"]
    g1 = nuove["57 G1"].astype(float)
    a205 = pd.read_csv(QUI / "risultati_duecentocinquesima" / "settimane_A.csv.gz", index_col=0)["netto"]
    qd = quota(vault.pannello_sviluppo(), pd.Index(LUNEDI), False)
    cand = {v: serie_del(pd.read_csv(QUI / "risultati_duecentosessantaquattresima" / f"settimane_{v}.csv.gz", index_col=0)["netto"], LUNEDI)
            for v in "AB"}
    out = {}
    for nb, base_full in (("F5", f5), ("G1", g1)):
        b = serie_del(base_full, LUNEDI)
        rif = a205.reindex(LUNEDI) if nb == "F5" else riferimento_g1(b, qd)
        sb, db, nn = sharpe(b), disc(b), anni_neg(b)
        sr, dr = sharpe(rif), disc(rif)
        for v, c in cand.items():
            corr = float(np.corrcoef(b, c)[0, 1])
            r = {"correlazione": corr, "sharpe_base": sb, "discesa_base": db, "anni_neg_base": nn, "per_anno_base": ast.per_anno_composto(b),
                 "sharpe_rif_btc": sr, "discesa_rif_btc": dr, "sharpe_candidata": sharpe(c), "discesa_candidata": disc(c),
                 "per_anno_candidata": ast.per_anno_composto(c)}
            for nome, peso in (("80_20", PESO), ("70_30", 0.7), ("50_50", 0.5)):
                m = peso * b + (1 - peso) * c
                sm = sharpe(m)
                r[nome] = {"sharpe": sm, "discesa": disc(m), "anni_neg": anni_neg(m), "per_anno": ast.per_anno_composto(m),
                           "c1": bool(sm - sb >= 0.10), "c2": bool(disc(m) >= db), "c3": bool(anni_neg(m) <= nn),
                           "c4": bool(sm > sr and disc(m) >= dr)}
                p95, perc, media = caso(b.to_numpy(), c.to_numpy(), sb, peso, sm - sb)
                r[nome] |= {"guadagno_vero": sm - sb, "p95_caso": p95, "percentile_vero_nel_caso": perc, "guadagno_medio_caso": media,
                            "c5": bool(sm - sb > p95)}
                r[nome]["passa"] = all(r[nome][k] for k in ("c1", "c2", "c3", "c4", "c5"))
                if nome == "80_20":
                    m.rename("netto").to_frame().to_csv(RIS / f"miscela_{nb}_{v}.csv.gz")
                    esito = "passa la scelta, conferma da fare" if r[nome]["passa"] else "non passa"
                    prove.registra(ID, f"{nb}_264{v}", {"base": nb, "candidata": f"264 {v}", "peso_base": PESO, "giri_caso": GIRI},
                                   "settimanale (lunedi' - domenica), 2021-01-04 .. 2024-12-23", len(LUNEDI),
                                   {k: x for k, x in r[nome].items() if k != "per_anno"}, esito,
                                   note="miscela di serie; ribilancio senza costo; periodo chiuso non aperto", seme=SEME, commit=cm)
            out[f"{nb}_264{v}"] = r
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "risultati": out}, indent=1,
                                                   default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    for k, r in out.items():
        m = r["80_20"]
        print(f"{k}: corr {r['correlazione']:.2f} | S miscela {m['sharpe']:.2f} base {r['sharpe_base']:.2f} rifBTC {r['sharpe_rif_btc']:.2f} | "
              f"disc {m['discesa']:.3f} base {r['discesa_base']:.3f} rif {r['discesa_rif_btc']:.3f} | anni neg {m['anni_neg']}/{r['anni_neg_base']} | "
              f"c1-5 {[int(m[x]) for x in ('c1','c2','c3','c4','c5')]} guad {m['guadagno_vero']:.2f} p95 {m['p95_caso']:.2f} perc {m['percentile_vero_nel_caso']:.2f} "
              f"| 70/30 S {r['70_30']['sharpe']:.2f} pass {r['70_30']['passa']} | 50/50 S {r['50_50']['sharpe']:.2f} pass {r['50_50']['passa']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
