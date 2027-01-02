"""Prova 068: dalle esecuzioni ai guadagni di ogni operazione (in frazione del valore della posizione)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_068.motore import CORSE, NY, SPECIALE, esegui, segnali_versione, chiusure, utc_di, em


def cambio(coppia: str):
    """Dollari per un'unità della seconda valuta, al minuto (apertura del minuto, o l'ultima prima)."""
    q = coppia[3:]
    if q == "USD": return lambda t: np.ones(len(t))
    diretto = q + "USD" in TUTTE
    x = dati.minuti(q + "USD" if diretto else "USD" + q, range(2015, 2025))
    tc = em(x.index); o = x["o"].to_numpy() if diretto else 1 / x["o"].to_numpy()
    return lambda t: o[np.maximum(np.searchsorted(tc, t, side="right") - 1, 0)]


def segnali_di(P: dict, v: str):
    S, conti = segnali_versione(P, v)
    if v == "C": S = S[S[:, 5] <= 75]
    return S, conti


def operazioni(coppia: str, P: dict, cu, S: np.ndarray, corsa: str):
    """Ritorna (tabella delle operazioni, pezzi per giorno di scambio, contatori)."""
    md, ms = CORSE[corsa]; sc = spese.scarto(coppia)
    d = P["d"]; X = chiusure(S)
    out, conta = esegui(P["t"], P["o"], P["h"], P["l"], d, P["f"], S, X, sc, md, ms)
    q = out[:, 0].astype(int); i = out[:, 1].astype(int); j = out[:, 2].astype(int); S = S[q]; X = X[q]
    lato = S[:, 2]; pe = out[:, 3]; pu = out[:, 4]; ti = P["t"][i]; tj = P["t"][j]
    ce = cu(ti); r = lato * (pu / pe - 1) * cu(tj) / ce
    td_i = (P["ny"][i] + 420) // 1440; td_j = (P["ny"][j] + 420) // 1440
    n = len(q); n_pos = np.zeros(n); n_neg = np.zeros(n); lira = np.zeros(n); pezzi = []
    for k in range(n):
        if td_j[k] == td_i[k]:
            pezzi.append((k, td_j[k], r[k])); continue
        prima = 0.0
        for g in range(td_i[k], td_j[k]):
            giorno = pd.Timestamp(int(g), unit="D")
            confine = utc_di(pd.DatetimeIndex([giorno + pd.Timedelta("17:00:00")]), NY)[0]
            z = max(np.searchsorted(P["t"], confine) - 1, i[k])
            segno = P["c"][z] * (1 if lato[k] > 0 else 1 + d[z] * md)
            val = lato[k] * (segno / pe[k] - 1) * cu(np.array([P["t"][z]]))[0] / ce[k]
            notte = 0.0
            if ms and g != SPECIALE:
                notte = float(spese.notte(coppia, [giorno], int(lato[k]))[0])
                if coppia.endswith("TRY") and lato[k] > 0:
                    notti = (3 if giorno.dayofweek == (3 if coppia in spese.GIOVEDI else 2) else 1) * (giorno.dayofweek < 5)
                    lira[k] -= 0.20 / 360 * notti
            n_pos[k] += max(notte, 0); n_neg[k] += min(notte, 0)
            pezzi.append((k, g, val - prima + notte)); prima = val
        pezzi.append((k, td_j[k], r[k] - prima))
    distanza = np.abs(S[:, 3] - S[:, 4]) / S[:, 4]
    df = pd.DataFrame(dict(T=S[:, 0].astype(np.int64), entrata=ti, uscita=tj, giorno=S[:, 1].astype(np.int64), lato=lato.astype(np.int8), motivo=out[:, 5].astype(np.int8),
        r=r + n_pos + n_neg, notte_pos=n_pos, notte_neg=n_neg, lira=lira, differenza=out[:, 6], scarto=out[:, 7] + out[:, 8],
        taglia=np.minimum(0.00005 / distanza, 0.10), R=distanza, stretta=distanza < 2 * d[i],
        subito=out[:, 9].astype(np.int8), ritardo=tj - X, i=i, j=j, pe=pe, ce=ce))
    return df, pd.DataFrame(pezzi, columns=["k", "g", "r"]), conta
