"""Riconto della prova 164 (presa di profitto e stop in giornata, SPY e QQQ): dati e segnali dal codice d'origine; lo stop esce all'apertura del minuto dopo.

    python3 -m stock.ricerca.prova_376.p164
"""
from stock.ricerca.prova_376 import comune as K
import itertools

import numpy as np
import pandas as pd
from numba import njit

from stock.ricerca.prova_164 import prova as P


@njit(cache=True)
def gioca(O, H, L, C, segno, presa, stop, dopo):
    """Come prova_164.gioca, senza costi. Rende entrata, uscita e tipo (0 niente, 1 fine, 2 presa, 3 stop). dopo=True: lo stop esce all'apertura del minuto dopo."""
    n = O.shape[0]; en = np.full(n, np.nan); us = np.full(n, np.nan); ti = np.zeros(n, np.int64)
    for d in range(n):
        s = segno[d]
        if s == 0 or np.isnan(s) or np.isnan(O[d, 0]): continue
        e = O[d, 0]; liv_p = e * (1 + s * presa / 100); liv_s = e * (1 - s * stop / 100); u = np.nan; ult = e; t = 1; ferm = False
        for m in range(O.shape[1]):
            if np.isnan(O[d, m]): continue
            o = O[d, m]
            if ferm: u = o; break
            basso, alto = L[d, m], H[d, m]
            if (s > 0 and basso <= liv_s) or (s < 0 and alto >= liv_s):
                t = 3
                if dopo: ferm = True
                else:
                    u = min(o, liv_s) if s > 0 else max(o, liv_s); break
            elif (s > 0 and alto >= liv_p) or (s < 0 and basso <= liv_p):
                u = liv_p; t = 2; break
            ult = C[d, m]
        if np.isnan(u): u = ult
        en[d] = e; us[d] = u; ti[d] = t
    return en, us, ti


def conto(ind, cc, s, en, us, ti, fondo, livello, leva=1.0):
    d = np.where(ti > 0, s, 0.0); rap = np.where(ti > 0, us / en, 1.0)
    if livello == "origine":
        c = np.where(ti > 0, 2 * 0.00005, 0.0)
    else:
        l = K.lato(fondo, livello); vend = np.where(d > 0, us, en)
        c = np.where(ti > 0, l + (l + np.where(ti == 3, K.scivolo(livello), 0.0)) * rap + K.tassa(np.where(ti > 0, vend, 1.0), livello) * np.where(d > 0, rap, 1.0), 0.0)
    x = pd.Series(d * (rap - 1) - c, index=ind)
    return dict(conto=leva * x + cc, op=int((ti > 0).sum()), spese=float(leva * c.sum()))


def scelta(S, fino, n_min=1.0):
    """Il criterio del codice d'origine (media positiva, t da 1, poi giorni buoni, poi t), sui soli giorni con un'operazione fino all'anno detto."""
    T = {}
    for k, (x, ti) in S.items():
        y = x[(x.index.year <= fino)]; y = y[ti[(x.index.year <= fino)] > 0]
        if len(y) > 2 and y.std() > 0:
            t = y.mean() / y.std() * np.sqrt(len(y))
            if y.mean() > 0 and t >= n_min: T[k] = ((y > 0).mean(), t)
    return max(T, key=T.get) if T else None


def main():
    S = {liv: {} for liv in K.LIVELLI + ("origine",)}; PO = {}; giorni = {}; fondi = {}; netti = {}
    for f in ("SPY", "QQQ"):
        M = P.minuti(f); seg = P.segnali(M); ind = M["Open"].index; cc = K.contanti(ind); q = [M[k].loc[:, P.E0:P.E1 - 1].to_numpy() for k in ("Open", "High", "Low", "Close")]
        for (n, s), p, st in itertools.product(seg.items(), P.PRESE, P.STOP):
            k = f"{f}|{n}|p{p}|s{st}"; fondi[k] = f; s = s.to_numpy(float)
            a, b = gioca(*q, s, p, st, True), gioca(*q, s, p, st, False)
            vecchia = P.gioca(*q, s, p, st, 0.00005); mia = np.where(b[2] > 0, s * (b[1] / b[0] - 1) - 0.0001, np.nan)
            assert np.allclose(vecchia, mia, equal_nan=True), k                     # la mia copia del motore ridà la serie del codice d'origine
            for liv in K.LIVELLI: S[liv][k] = conto(ind, cc, s, *a, f, liv)
            S["origine"][k] = conto(ind, cc, s, *b, f, "origine"); PO[k] = conto(ind, cc, s, *b, f, "vere")
            netti[k] = (S["vere"][k]["conto"] - cc, a[2])
    fissata = scelta(netti, 2020)
    print("scelta col criterio d'origine sul 2016-2020:", fissata)
    R = K.giudica_tutte(164, S, K.spy_totale(), fissata=fissata, fondi=fondi, n=480, note="fissata = criterio del codice d'origine sul 2016-2020")
    K.stampa(R, fissata, 9)
    K.giudica_tutte(164, {"vere": PO}, K.spy_totale(), fissata=fissata, fondi=fondi, n=480, lettura="stop al prezzo esatto", note="accanto: prezzo dello stop d'origine, spese vere")
    # la scelta anno per anno del codice d'origine, con le spese vere
    pezzi, nomi = [], []
    for a in range(2018, 2025):
        v = scelta(netti, a - 1); nomi.append(v)
        if v: x = S["vere"][v]["conto"]; pezzi.append(x[x.index.year == a])
    w = pd.concat(pezzi); r = K.valuta(w, K.contanti(w.index), K.spy_totale(), None, None, 1)
    print("anno per anno dal 2018:", nomi[:3], f"conto {r['annuo']*100:.1f}% dd {r['discesa']*100:.0f}% sh {r['sharpe']:.2f} t {r['t']:.2f} neg {r['anni_perdita']} {r['anni_prima']} SPY {r['spy_annuo']*100:.1f}%")


if __name__ == "__main__":
    main()
