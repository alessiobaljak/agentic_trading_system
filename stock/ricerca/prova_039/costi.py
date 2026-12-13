"""Prova 39: costi misurati (prova 30) al posto della stima. Solo il costo per lato cambia; i file d'origine non si toccano.
Fasce per posto negli scambi del mese (VERIFICA.md punti 3-6). Finestre: chiusura = 15:59:50, apertura = 10:00:00."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).parent
FILE_COSTI = QUI.parent / "prova_030/risultati/costi_per_fascia.csv"
FASCE = ("rango 1-25", "rango 26-100", "rango 101-250", "rango 251-500")
LIMITI = (25, 100, 250, 500)
FIN = {"chiusura": "15:59:50", "apertura": "10:00:00"}
COSTO_SPY_STIMA = 0.0001


def tabella() -> dict:
    d = pd.read_csv(FILE_COSTI)
    assert (d["origine"] == "misura").all() and d["anno"].nunique() == 9
    m = d.groupby(["fascia", "finestra"])["costo_per_lato"].mean()
    return {(f, mom): float(m[(f, FIN[mom])]) for f in FASCE for mom in FIN}


def costo_da_rango(R: np.ndarray, momento: str, t: dict | None = None) -> np.ndarray:
    """R: posti (0 = il piu' scambiato), NaN = fuori dall'elenco -> valore di 251-500. Restituisce la matrice dei costi per lato."""
    t = t or tabella()
    out = np.full(R.shape, t[(FASCE[3], momento)])
    Rn = np.where(np.isnan(R), 1e9, R)
    for f, lim in reversed(list(zip(FASCE, LIMITI))):
        out = np.where(Rn < lim, t[(f, momento)], out)
    return out


def rango_mensile(date: pd.DatetimeIndex, simboli, n: int = 500) -> np.ndarray:
    from stock.ricerca import dati_comuni as dc
    u = dc.universo_mensile(n).reset_index(drop=True)
    u["pos"] = u.groupby("mese").cumcount()
    M = u.pivot(index="mese", columns="simbolo", values="pos").reindex(columns=list(simboli))
    return M.reindex(date.to_period("M").to_timestamp()).to_numpy(float)
