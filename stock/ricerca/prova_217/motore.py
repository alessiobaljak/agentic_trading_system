"""Prova 217: la regola del regista (REGOLE.md sezione 3 e 4). Funzioni pure sugli array, senza letture di file."""
from __future__ import annotations

import numpy as np
import pandas as pd

TETTO_QUOTA, FINESTRA_VOL, MINIMO_STORIA, MINIMO_DISPONIBILI = 0.25, 63, 252, 8
SPESA, DEBITO, LEVA_MAX, LEVA_RIENTRO = 0.0005, 0.0675, 2.0, 1.9


def decisioni(cal: pd.DatetimeIndex) -> list:
    """Posizione D dell'ultimo giorno di borsa di ogni mese che ha ancora D+2 nel calendario."""
    m = cal.to_period("M")
    return [i for i in range(len(cal) - 2) if m[i] != m[i + 1]]


def disponibili(D: int, primo: np.ndarray) -> np.ndarray:
    return (D - primo) >= MINIMO_STORIA                       # rendimenti datati primo..D-1


def accese(D: int, N: int, R: np.ndarray, c: np.ndarray, cassa: np.ndarray, primo: np.ndarray) -> np.ndarray:
    comp = np.prod(1 + R[D - N:D], axis=0) - 1
    soglia = np.where(cassa, np.prod(1 + c[D - N:D]) - 1, 0.0)
    return disponibili(D, primo) & (comp > soglia)


def quote_uguali(on: np.ndarray, tetto: float | None = TETTO_QUOTA) -> np.ndarray:
    n = int(on.sum())
    if not n:
        return np.zeros(len(on))
    w = 1.0 / n if tetto is None else min(1.0 / n, tetto)
    return np.where(on, w, 0.0)


def quote_inverso_vol(on: np.ndarray, sd: np.ndarray, tetto: float = TETTO_QUOTA) -> np.ndarray:
    w = np.zeros(len(on))
    liberi = on.copy()
    resto = 1.0
    iv = 1.0 / np.maximum(sd, 1e-12)
    while liberi.any() and resto > 1e-12:
        prova = np.where(liberi, iv, 0.0)
        prova = resto * prova / prova.sum()
        sopra = liberi & (prova > tetto + 1e-12)
        if not sopra.any():
            w[liberi] = prova[liberi]
            break
        w[sopra] = tetto
        liberi &= ~sopra
        resto = 1.0 - w.sum()
    return w


def moltiplicatore(D: int, w: np.ndarray, R: np.ndarray, c: np.ndarray, spy: np.ndarray) -> float:
    if not w.sum() > 0:
        return 1.0
    a = slice(D - FINESTRA_VOL, D)
    paniere = R[a] @ w + (1 - w.sum()) * c[a]
    sp = paniere.std(ddof=1)
    return float(spy[a].std(ddof=1) / sp) if sp > 0 else 1.0


def con_tetto(m: float, w: np.ndarray, L: np.ndarray) -> float:
    lorda = float((w * L).sum())
    return min(m, LEVA_RIENTRO / lorda) if lorda > 0 else m


def decidi(D: int, p: dict, on: np.ndarray, rischio_spy: bool, pesi: str = "uguali", tetto: float | None = TETTO_QUOTA) -> dict:
    """Quote w (prima del moltiplicatore), m voluto, m dopo il tetto, fette obiettivo q = m x w. Usa solo dati fino a D-1."""
    if pesi == "inverso_vol":
        w = quote_inverso_vol(on, p["R"][D - FINESTRA_VOL:D].std(axis=0, ddof=1))
    else:
        w = quote_uguali(on, tetto)
    m0 = moltiplicatore(D, w, p["R"], p["c"], p["spy"]) if rischio_spy else 1.0
    m = con_tetto(m0, w, p["L"])
    return {"on": on, "w": w, "m_voluto": m0, "m": m, "q": m * w}


def simula(p: dict, ordini: dict, t0: int, spesa: float = SPESA, debito: float = DEBITO) -> dict:
    """ordini = {giorno in cui le fette nuove prendono effetto: q}. Conto da 1, dal giorno t0 (tutto in contanti) alla fine."""
    cal, R, c, L = p["cal"], p["R"], p["c"], p["L"]
    gap = pd.Series(cal, index=cal).diff().dt.days.fillna(1).to_numpy(float)
    T, n = len(cal), R.shape[1]
    E, f, taglia = 1.0, np.zeros(n), False
    x, costo, prestito, interesse, scambio, contanti, leva_a, leva_c = (np.zeros(T) for _ in range(8))
    contr, fette = np.zeros((T, n)), np.zeros((T, n))
    tagli, morto = 0, False
    for t in range(t0, T):
        E0 = E
        nuovo = None
        if t in ordini:
            nuovo = ordini[t] * E
        elif taglia:
            nuovo = f * LEVA_RIENTRO / (float((f * L).sum()) / E)
            tagli += 1
        if nuovo is not None:
            mosso = float((np.abs(nuovo - f) * L).sum())
            costo[t] = spesa * mosso / E0
            scambio[t] = mosso / E0
            E -= spesa * mosso
            f = nuovo.copy()
        cassa = E - f.sum()
        leva_a[t] = float((f * L).sum()) / E
        i = cassa * c[t] if cassa > 0 else cassa * debito / 360 * gap[t]
        contr[t] = f * R[t] / E0
        fette[t] = f / E0
        contanti[t] = cassa / E0
        interesse[t], prestito[t] = max(i, 0.0) / E0, max(-i, 0.0) / E0
        guadagno = float((f * R[t]).sum())
        f = f * (1 + R[t])
        E = E + guadagno + i
        if E <= 0:
            x[t], morto = -1.0, True
            break
        x[t] = E / E0 - 1
        leva_c[t] = float((f * L).sum()) / E
        taglia = leva_c[t] > LEVA_MAX
    idx = cal[t0:]

    def s(a):
        return pd.Series(a[t0:], index=idx)

    return {"x": s(x), "costo": s(costo), "prestito": s(prestito), "interesse": s(interesse), "scambio": s(scambio), "contanti": s(contanti),
            "leva_apertura": s(leva_a), "leva_chiusura": s(leva_c), "contributi": contr[t0:], "fette": fette[t0:], "tagli": tagli, "morto": morto}
