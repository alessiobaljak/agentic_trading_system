"""Prova 72 bis: il conto (SPY + scorpori) e la singola operazione. Letture: AMBIGUITA_BIS.md (punti 14-16)."""
import numpy as np
import pandas as pd

SEC = 20.60e-6; C_SPY = 0.0001; C_AZ = 0.0005
VERSIONI = {"V0": (21, 252, .05, 1.0), "V1": (21, 126, .05, 1.0), "V2": (63, 252, .05, 1.0), "V3": (21, 252, .025, .5)}   # k, H, tetto, somma


def operazione(o: np.ndarray, c: np.ndarray, i1: int, k: int, H: int):
    """o, c = aperture e chiusure rettificate sul calendario (NaN dove non c'è barra); i1 = indice del giorno 1.
    Ordine all'apertura della seduta k+1; uscita alla chiusura della seduta k+H o all'ultima barra. Torna (entrata, uscita, ancora aperta)."""
    n = len(o); barre = np.flatnonzero(np.isfinite(c))
    dopo = barre[barre >= i1 + k]
    if not len(dopo): return None
    e = int(dopo[0]); piano = i1 + k + H - 1
    oltre = barre[barre >= max(piano, e)]
    if len(oltre): return e, int(oltre[0]), False
    u = int(barre[-1])
    return e, u, bool(u == n - 1)


def pesi(n: int, tetto: float, somma: float) -> float:
    return min(tetto, somma / n) if n else 0.0


def conto(ops: list, spy_o: np.ndarray, spy_c: np.ndarray, tetto=.05, somma=1.0, costo=C_AZ):
    """ops = [(entrata, uscita, aperta_alla_fine, o, c)]. Torna (valore del conto a ogni chiusura, scorpori aperti, peso massimo di SPY negativo)."""
    N = len(spy_c); E_, U_ = {}, {}
    for j, op in enumerate(ops):
        E_.setdefault(op[0], []).append(j)
        if not op[2]: U_.setdefault(op[1], []).append(j)
    spy = 1.0 / (1 + C_SPY); val, prezzo = {}, {}; eq = np.empty(N); aperti = np.zeros(N); minimo = 0.0; eq[0] = spy

    def ribilancia(t, P, esce):
        nonlocal spy, minimo
        tot = spy + sum(val.values()); resta = [j for j in val if j not in esce]
        mobili = [j for j in resta if np.isfinite(P(j))]; fermi = sum(val[j] for j in resta if j not in mobili)
        w = pesi(len(resta), tetto, somma); spese = 0.0
        for _ in range(6):
            netto = tot - spese; bers = {j: w * netto for j in mobili}
            s = sum(bers.values())
            if s > netto - fermi and s > 0: bers = {j: v * max(netto - fermi, 0) / s for j, v in bers.items()}
            nspy = netto - fermi - sum(bers.values())
            spese = 0.0
            for j in mobili: delta = bers[j] - val[j]; spese += abs(delta) * costo + max(-delta, 0) * SEC
            for j in esce: spese += val[j] * (costo + SEC)
            spese += abs(nspy - spy) * C_SPY + max(spy - nspy, 0) * SEC
        for j in esce: del val[j], prezzo[j]
        for j in mobili: val[j] = bers[j]
        spy = tot - spese - sum(val.values()); minimo = min(minimo, spy)

    for t in range(1, N):
        spy *= spy_o[t] / spy_c[t - 1]
        for j in val:                                              # dalla chiusura di ieri (ultima nota) all'apertura
            p = ops[j][3][t]
            if np.isfinite(p): val[j] *= p / prezzo[j]; prezzo[j] = p
        if t in E_:
            for j in E_[t]: val[j] = 0.0; prezzo[j] = ops[j][3][t]
            ribilancia(t, lambda j: ops[j][3][t], [])
        spy *= spy_c[t] / spy_o[t]
        for j in val:
            p = ops[j][4][t]
            if np.isfinite(p): val[j] *= p / prezzo[j]; prezzo[j] = p
        aperti[t] = len(val)
        if t in U_: ribilancia(t, lambda j: ops[j][4][t], U_[t])
        eq[t] = spy + sum(val.values())
    return eq, aperti, minimo


def per_operazione(op, spy_o, spy_c, costo=C_AZ) -> float:
    """Guadagno netto dello scorporo meno lo SPY degli stessi giorni."""
    e, u, ap, o, c = op
    fine = c[u] if np.isfinite(c[u]) else c[:u + 1][np.isfinite(c[:u + 1])][-1]
    r = fine / o[e] * (1 if ap else 1 - costo - SEC) / (1 + costo) - 1
    return float(r - (spy_c[u] / spy_o[e] - 1))
