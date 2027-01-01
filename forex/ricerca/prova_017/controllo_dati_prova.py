"""Controllo dei dati prima del calcolo: file presenti, tabella completa, fine al 2024."""
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
mancano = [f"{c}_{a}" for c in TUTTE for a in range(2016, 2025) if not list((dati.DATI / "minuti").glob(f"{c}_{a}*.parquet"))]
tab = pd.read_csv(spese.QUI / "differenze.csv")
print("coppie", len(TUTTE), "gruppo", len(PRINCIPALI + INCROCI), "file mancanti", len(mancano), mancano[:5])
print("differenze: coppie", tab.coppia.nunique(), "anni per coppia min", tab.groupby("coppia").anno.nunique().min())
print("giorni di calendario", len(dati.calendario()))
