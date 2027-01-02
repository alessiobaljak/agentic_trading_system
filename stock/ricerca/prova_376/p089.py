"""Riconto della prova 89 (area di rumore su SPY e QQQ): segnali, prezzi e giorni dal codice d'origine importato; qui cambiano solo i costi.

    python3 -m stock.ricerca.prova_376.p089
"""
from stock.ricerca.prova_376 import comune as K          # per primo: fissa i processori
import numpy as np
import pandas as pd

from stock.ricerca.prova_089 import prova as P

CONF = {"V1": (P.Param(), "SPY", 1.0), "V2": (P.Param(), "QQQ", 1.0), "V3": (P.Param(stop=False), "SPY", 1.0), "V4": (P.Param(corto=False), "SPY", 1.0), "V5": (P.Param(), "SPY", -1.0)}


def conto(giorni, ops, fondo, segno, livello, leva=1.0):
    """Netto del giorno: verso per mossa, meno scarto d'entrata e d'uscita (più lo scivolamento se esce per stop) e tassa sulla vendita."""
    s = pd.Series(0.0, index=giorni); sp = pd.Series(0.0, index=giorni)
    if livello == "origine":
        s = P.serie_netta(giorni, ops, segno=segno); sp.loc[ops["data"].to_numpy()] = 2 * P.LATO + P.SEC
    else:
        l = K.lato(fondo, livello); rap = (ops["uscita"] / ops["ingresso"]).to_numpy(); d = segno * ops["verso"].to_numpy()
        fuori = l + np.where(ops["motivo"] == "stop", K.scivolo(livello), 0.0)
        vend = np.where(d > 0, ops["uscita"], ops["ingresso"]); valv = np.where(d > 0, rap, 1.0)
        c = l + fuori * rap + K.tassa(vend, livello) * valv
        s.loc[ops["data"].to_numpy()] = d * ops["raw"].to_numpy() - c; sp.loc[ops["data"].to_numpy()] = c
    return dict(conto=leva * s + K.contanti(giorni), op=len(ops), spese=float(leva * sp.sum()))


def operazioni():
    D = {f: P.prepara(f) for f in ("SPY", "QQQ")}
    return {v: P.esegui(*D[f], p) for v, (p, f, _) in CONF.items()}


def main():
    O = operazioni()
    S = {liv: {v: conto(*O[v], CONF[v][1], CONF[v][2], liv) for v in CONF} for liv in K.LIVELLI + ("origine",)}
    R = K.giudica_tutte(89, S, K.spy_totale(), fissata="V1", fondi={v: c[1] for v, c in CONF.items()}, n=6, note="5 versioni piu il controllo a caso contate come 6")
    K.stampa(R, "V1")
    return O, R


if __name__ == "__main__":
    main()
