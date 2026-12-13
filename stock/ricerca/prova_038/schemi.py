"""Prova 38: gli schemi giornalieri dello scanner della skill (logica copiata da .claude/skills/trader-scanner/scan.py: rsi, find_setups,
scan_daily), calcolati per tutti i giorni in una volta (vettorizzati). I controlli contro scan.py stanno in test_prova038_schemi.py.
Un giorno g di borsa = il giorno in cui si entra; lo scanner gira prima dell'apertura di g sulle chiusure fino al giorno di borsa prima (t)."""
from __future__ import annotations

import numpy as np
import pandas as pd

MESI_FINESTRA = 3         # Yahoo spark range=3mo
MIN_BARRE = 30            # scan.MIN_DAILY_BARS
PREZZO_MIN, VOLUME_MIN = 5.0, 1_000_000   # scan.py daily: --min-price 5, --min-volume 1000000
SCHEMI = ["breakout_20d", "bull_flag", "reclaim_ma20", "oversold", "oversold_bounce"]
N = 14


def rsi_matrice(W: np.ndarray, lung: np.ndarray, n: int = N) -> np.ndarray:
    """scan.rsi su ogni riga: W (D, L) chiusure allineate a sinistra (NaN dopo la lunghezza), lung (D,) = numero di chiusure usate. NaN se lung < n + 1."""
    D, L = W.shape
    d = np.diff(W, axis=1)                       # (D, L-1)
    g = np.where(np.isfinite(d), np.maximum(d, 0.0), 0.0)
    lo = np.where(np.isfinite(d), np.maximum(-d, 0.0), 0.0)
    ag, al = g[:, :n].sum(1) / n, lo[:, :n].sum(1) / n
    for i in range(n, L - 1):
        m = i < (lung - 1)
        ag = np.where(m, (ag * (n - 1) + g[:, i]) / n, ag)
        al = np.where(m, (al * (n - 1) + lo[:, i]) / n, al)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.where(al > 0, 100 - 100 / (1 + ag / np.where(al > 0, al, 1)), 100.0)
    return np.where(lung >= n + 1, r, np.nan)


def schemi_simbolo(date: np.ndarray, close: np.ndarray, vol: np.ndarray, giorni: pd.DatetimeIndex, prec: np.ndarray):
    """Per un simbolo: date (ordinate, datetime64), chiusure, volumi; giorni = i giorni di entrata g; prec[k] = giorno t (giorno di borsa prima di g_k).
    Ritorna un DataFrame con una riga per (giorno g con scansione valida): tag booleani, livello_alto (breakout/bandiera), ma20, prezzo, volume, dollari."""
    pos_t = np.searchsorted(date, prec.values.astype("datetime64[ns]"), side="right") - 1      # indice dell'ultima barra con data <= t
    ok = (pos_t >= 0)
    ok &= date[np.maximum(pos_t, 0)] == prec.values.astype("datetime64[ns]")                    # l'ultima barra deve essere quella del giorno t
    inizio = np.array([(g - pd.DateOffset(months=MESI_FINESTRA)).to_datetime64() for g in giorni])
    pos_s = np.searchsorted(date, inizio, side="left")
    lung = pos_t - pos_s + 1
    ok &= lung >= MIN_BARRE
    idx = np.flatnonzero(ok)
    if len(idx) == 0:
        return None
    L = int(lung[idx].max())
    W = np.full((len(idx), L), np.nan)
    for r, k in enumerate(idx):
        W[r, :lung[k]] = close[pos_s[k]:pos_t[k] + 1]
    lg = lung[idx]
    ultimo = W[np.arange(len(idx)), lg - 1]

    def col(back):          # c[-back]
        return W[np.arange(len(idx)), lg - back]
    hi20 = np.nanmax(np.stack([col(b) for b in range(2, 22)]), axis=0)
    ma20 = np.stack([col(b) for b in range(1, 21)]).mean(0)
    ma20_prev = np.stack([col(b) for b in range(2, 22)]).mean(0)
    run = col(6) / col(16) - 1
    ult5 = np.stack([col(b) for b in range(1, 6)])
    rng5 = (ult5.max(0) - ult5.min(0)) / ultimo
    r = rsi_matrice(W, lg)
    r_prev = rsi_matrice(W, lg - 1)
    out = pd.DataFrame({
        "g": giorni[idx], "prezzo": ultimo, "volume": vol[pos_t[idx]],
        "breakout_20d": ultimo > hi20,
        "bull_flag": (run > 0.10) & (rng5 < 0.05),
        "reclaim_ma20": (col(2) < ma20_prev) & (ultimo > ma20),
        "oversold": np.isfinite(r) & (r < 30),
        "oversold_bounce": np.isfinite(r_prev) & (r_prev < 30) & (ultimo > col(2)),
        "livello_20d": np.stack([col(b) for b in range(1, 21)]).max(0),   # chiusura piu' alta delle 20 sedute fino a t (t compreso)
        "livello_bandiera": ult5.max(0),                                  # massimo delle 5 chiusure della bandiera
        "ma20": ma20, "rsi": r})
    return out
