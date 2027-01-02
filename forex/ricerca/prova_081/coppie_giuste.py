"""Prova 081: da quote per valuta (contro dollaro) a quote per coppia, con meno valore aperto e meno scambi possibile.

Ogni giorno si risolve un piccolo problema lineare: la somma delle coppie deve dare la quota chiesta di ogni valuta; si minimizza il margine della notte per `attesa` notti
più il costo di passare dalle quote di ieri a quelle di oggi. I costi usati per SCEGLIERE la coppia sono costanti tonde scritte qui (non la tabella delle differenze)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import linprog
from forex.ricerca.coppie import TUTTE

COSTO = {"USD": 0.6, "EUR": 0.6, "JPY": 0.8, "GBP": 0.9, "CHF": 1.0, "CAD": 1.1, "AUD": 1.1, "NZD": 1.5, "SEK": 1.9, "NOK": 2.2}      # punti base per valuta: il costo tondo di un giro è la media delle due


def costo(c: str) -> float:
    return (COSTO[c[:3]] + COSTO[c[3:]]) * 1e-4


def scegli(W: pd.DataFrame, attesa: float = 5.0, tetto: float = 5.0, minima: float = 0.0) -> pd.DataFrame:
    """minima = se nessuna valuta cambia di più di così rispetto all'ultimo ribilanciamento, non si tocca niente."""
    val = list(W.columns); cop = [c for c in TUTTE if c[:3] in COSTO and c[3:] in COSTO and {c[:3], c[3:]} - {"USD"} <= set(val)]; m = len(cop); n = len(val)
    A = np.zeros((n, m))
    for j, c in enumerate(cop):
        if c[:3] in val: A[val.index(c[:3]), j] = 1.0
        if c[3:] in val: A[val.index(c[3:]), j] = -1.0
    I = np.eye(m); O = np.zeros((n, m)); eq = sparse.csr_matrix(np.block([[A, -A, O, O], [I, -I, -I, I]])); ct = np.array([costo(c) for c in cop]); ob = np.r_[np.full(2 * m, .0075 / 360 * 7 / 5 * attesa), ct / 2 + 2e-5, ct / 2 + 2e-5]
    x = np.zeros(m); fatto = np.zeros(n); out = np.zeros((len(W), m)); w = W.fillna(0.0).to_numpy()
    for t in range(len(w)):
        if np.abs(w[t] - fatto).max() > minima or (not w[t].any() and fatto.any()):
            r = linprog(ob, A_eq=eq, b_eq=np.r_[w[t], x], bounds=(0, None), method="highs")
            if r.status != 0: raise RuntimeError(f"nessuna soluzione il {W.index[t].date()}: {r.message}")
            x = np.round(r.x[:m] - r.x[m:2 * m], 6); fatto = w[t]; g = np.abs(x).sum(); x = x * min(1.0, tetto / g) if g > 0 else x
        out[t] = x
    return pd.DataFrame(out, index=W.index, columns=cop)
