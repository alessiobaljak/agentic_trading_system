"""Riconto della prova 8 (l'ultima mezz'ora dello SPY segue la prima): segnali e prezzi dal codice d'origine; cambiano solo i costi.

    python3 -m stock.ricerca.prova_376.p008
"""
from stock.ricerca.prova_376 import comune as K
import numpy as np
import pandas as pd

from stock.ricerca.prova_008 import prova as P


def conto(t, ok, nome, uscita, livello):
    netto, lordo, lato_, v = P.serie_variante(t, ok, nome, uscita)
    if livello == "origine":
        x = netto.dropna(); spese = (lato_.reindex(x.index) != 0) * P.COSTO
    else:
        ex = v["c1559"] if uscita == "1559" else v["ufficiale"]
        rap = ex / v["o1530"]; l = K.lato("SPY", livello)
        fuori = l if uscita == "1559" else (0.0 if livello == "zero" else K.ASTA / ex)
        vend = np.where(lato_ > 0, ex, v["o1530"]); valv = np.where(lato_ > 0, rap, 1.0)
        spese = (lato_ != 0) * (l + fuori * rap + K.tassa(vend, livello) * valv); x = (lordo - spese).dropna(); spese = spese.reindex(x.index)
    return dict(conto=x + K.contanti(x.index), op=int((lato_.reindex(x.index) != 0).sum()), spese=float(spese.sum()))


def main():
    t, ok = P.giorni_validi()
    nomi = {f"{n}|{u}": (n, u) for u in ("1559", "ufficiale") for n in ("1", "2", "3")}
    S = {liv: {k: conto(t, ok, *a, liv) for k, a in nomi.items()} for liv in K.LIVELLI + ("origine",)}
    prima = {}
    for k in nomi:
        if k.endswith("1559"):
            x = S["vere"][k]["conto"]; x = x[x.index.year <= 2020]; prima[k] = K.E.sharpe(x - K.contanti(x.index))
    fissata = max(prima, key=prima.get)
    print("2016-2020, Sharpe:", {k: round(v, 2) for k, v in prima.items()}, "-> fissata", fissata)
    R = K.giudica_tutte(8, S, K.spy_totale(), fissata=fissata, fondi={k: "SPY" for k in nomi}, n=6, note="fissata = migliore del 2016-2020")
    K.stampa(R, fissata)


if __name__ == "__main__":
    main()
