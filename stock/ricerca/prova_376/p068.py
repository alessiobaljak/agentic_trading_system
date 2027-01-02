"""Riconto della prova 68 (ultima mezz'ora dopo i giorni grandi, SPY e QQQ): segnali e prezzi dal codice d'origine; cambiano solo i costi.

    python3 -m stock.ricerca.prova_376.p068
"""
from stock.ricerca.prova_376 import comune as K
import numpy as np
import pandas as pd

from stock.ricerca.prova_068 import prova as P

NOMI = [v for v in P.VARIANTI if v.startswith("V")]


def conto(T, v, livello, dff, leva=1.0):
    f, soglia, quota, vol = P.VARIANTI[v][:4]
    t = T[f]; lato_ = P.segnale(t, soglia, vol, False)
    if livello == "origine":
        d = P.serie(t, lato_, quota, dff); netto, spese = d["netto"], d["costo"]
    else:
        g = t[t["valido"]]; d = lato_.reindex(g.index).fillna(0.0); rap = g["c1559"] / g["o1530"]; l = K.lato(f, livello)
        vend = np.where(d > 0, g["c1559"], g["o1530"]); valv = np.where(d > 0, rap, 1.0)
        spese = quota * (d != 0) * (l + l * rap + K.tassa(vend, livello) * valv); netto = quota * d * (rap - 1) - spese
    return dict(conto=leva * netto + K.contanti(netto.index), op=int((lato_.reindex(netto.index).fillna(0) != 0).sum()), spese=float(leva * spese.sum()))


def main():
    T = {f: P.tabella(P.leggi_minuti(f)) for f in ("SPY", "QQQ")}; dff = P.carica_dff()
    S = {liv: {v: conto(T, v, liv, dff) for v in NOMI} for liv in K.LIVELLI + ("origine",)}
    R = K.giudica_tutte(68, S, K.spy_totale(), fissata="V1", fondi={v: P.VARIANTI[v][0] for v in NOMI}, n=6)
    K.stampa(R, "V1")


if __name__ == "__main__":
    main()
