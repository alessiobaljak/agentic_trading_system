"""Prova 84: lettura dei minuti già scaricati dalla prova 19 (SPY, QQQ, IWM, barre 0-389 di ogni seduta). Non modifica nessun file."""
from __future__ import annotations
import numpy as np
import pandas as pd
from stock.ricerca import dati_comuni as dc, vault

FONDI = ["SPY", "QQQ", "IWM"]
MIN_BARRE = 380
INIZIO, FINE = pd.Timestamp("2016-01-01"), vault.FINE_SVILUPPO


def carica_minuti():
    """Dizionario per fondo: date (giorni con file), O,H,L,C (n,390), quante (n,). Solo giorni <= 31/12/2024."""
    files = sorted(dc.DATI.glob("p19_min_*.npz"))
    date, O, H, L, C, Q = [], {f: [] for f in FONDI}, {f: [] for f in FONDI}, {f: [] for f in FONDI}, {f: [] for f in FONDI}, {f: [] for f in FONDI}
    for f in files:
        g = pd.Timestamp(f.stem.split("_")[-1])
        if g > FINE or g < INIZIO:
            continue
        z = np.load(f)
        s = [str(x) for x in z["simboli"][:3]]
        assert s == FONDI, (f.name, s)
        b = z["barre"][:3]
        date.append(g)
        for i, fo in enumerate(FONDI):
            O[fo].append(b[i, :, 0]); H[fo].append(b[i, :, 1]); L[fo].append(b[i, :, 2]); C[fo].append(b[i, :, 3]); Q[fo].append(int(z["quante"][i]))
    out = {"date": pd.DatetimeIndex(date)}
    for fo in FONDI:
        out[fo] = {"O": np.array(O[fo]), "H": np.array(H[fo]), "L": np.array(L[fo]), "C": np.array(C[fo]), "q": np.array(Q[fo])}
    vault.controlla_serie(out["date"], prova=84)
    return out
