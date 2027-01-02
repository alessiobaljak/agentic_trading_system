"""Prova 51, lettura a parte: 15 gennaio 2015 (spese di gennaio 2016), e incertezza del guadagno lordo medio sul 2016-2024 (per giorno).
Uso: PYTHONPATH=. python3 forex/ricerca/prova_051/gennaio2015.py"""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca.prova_051 import calcola as ca
from forex.ricerca.prova_051.esegui import registra

QUI = Path(__file__).parent
s, giorni = ca.segnali([2014, 2015])
e = s[s.giorno == pd.Timestamp("2015-01-15")]
if e.empty:
    print("15 gennaio 2015: nessuna scossa")
    registra("15 gennaio 2015", "calcolata: nessuna scossa", nota="lettura a parte")
else:
    print("scossa: blocco", int(e.blocco.iloc[0]), "verso", int(e.verso.iloc[0]), "T", e["T"].iloc[0])
    righe = []
    for c in ca.TUTTE15:
        x, _, _ = ca.operazioni(c, e, giorni, [2014, 2015], np.array([0]))
        for v in ca.VERSIONI:
            y = x[(x.versione == ("A" if v == "C" else v)) & (x.ritardo if v == "C" else True)]
            righe += [(v, c, q.lordo, q.netto, q.peggiore) for q in y.itertuples()]
    t = pd.DataFrame(righe, columns=["versione", "coppia", "lordo", "netto", "peggiore"])
    t.to_csv(QUI / "gennaio2015.csv", index=False, float_format="%.6f")
    g = t[t.coppia.isin(ca.GRUPPO)]
    for v, z in g.groupby("versione"):
        print(v, "operazioni", len(z), f"sul conto {0.25 * z.netto.sum():+.3%}, peggiore singola {z.peggiore.min():+.3%}")
    registra("15 gennaio 2015", "calcolata", nota="lettura a parte")

for v in ca.VERSIONI:
    o = pd.read_csv(QUI / f"operazioni_{v}.csv.gz")
    o = o[o.coppia.isin(ca.GRUPPO)]
    for nome, k in (("tutti", o.lato != 0), ("borsa giu", o.lato < 0), ("borsa su", o.lato > 0)):
        d = o[k].groupby("giorno").lordo.mean()
        print(v, nome, f"lordo medio per giorno {d.mean():+.5%}, t {d.mean() / d.std() * np.sqrt(len(d)):.2f}, giorni {len(d)}")
