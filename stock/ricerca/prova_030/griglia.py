"""Prova 30: lo scarto vero. Elenco esatto di giorni, finestre e fasce (scritto prima di ogni calcolo, 13 dicembre 2026).
Legge solo il calendario dei giorni di borsa da dati/SPY.csv (date, niente prezzi)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DATI = Path(__file__).resolve().parents[1] / "dati"
PASSO = 20                       # un giorno di borsa ogni 20, a partire dal primo (n. 1, 21, 41, ...)
INIZIO, FINE_SVILUPPO = "2016-01-04", "2024-12-31"
FINESTRE = [("10:00:00", 10), ("12:00:00", 10), ("15:30:00", 10), ("15:55:00", 10), ("15:59:50", 10)]  # (ora di New York, secondi)
FASCE_RANGO = [(1, 25), (26, 100), (101, 250), (251, 500)]
FASCE_PREZZO = [(0, 20), (20, 100), (100, 1e9)]
IMPORTI = (1_000, 10_000, 100_000)
MAX_PAGINE, GRUPPO, GRUPPO_RIDOTTO = 20, 50, 10


def giorni() -> tuple[list[str], list[str]]:
    d = pd.read_csv(DATI / "SPY.csv", usecols=["Date"])["Date"].astype(str)
    d = d[d >= INIZIO].reset_index(drop=True)
    scelti = d.iloc[::PASSO].tolist()
    return [x for x in scelti if x <= FINE_SVILUPPO], [x for x in scelti if x > FINE_SVILUPPO]


if __name__ == "__main__":
    dev, chiuso = giorni()
    print("giorni 2016-2024:", len(dev), "| dal 2025 (da leggere una volta, dopo):", len(chiuso))
    print("finestre:", len(FINESTRE), "| celle massime (giorni x finestre x 500 titoli):", len(dev) * len(FINESTRE) * 500)
