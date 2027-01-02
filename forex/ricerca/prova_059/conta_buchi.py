"""Prova 059: conta, anno per anno, i giorni con un prezzo fra le 9 e le 11 di New York ma nessun minuto fra le 11:00 e le 11:05 (28 coppie)."""
import gc
import numpy as np
import pandas as pd
from forex.ricerca.prova_059 import calcolo as K

cal = K.calendario("2016-01-01", "2024-12-31"); senza, mancanti, con = 0, 0, 0
for c in K.GRUPPI["28"]:
    g = K.giornaliero(K.minuti(c, range(2016, 2025)), cal)
    senza = senza + g["p"].isna().groupby(cal.year).sum()
    mancanti = mancanti + (g["p"].notna() & (g["ie"] < 0)).groupby(cal.year).sum()
    con = con + g["p"].notna().groupby(cal.year).sum(); gc.collect()
print("senza prezzo 9-11", senza.to_dict()); print("con prezzo ma senza 11:00-11:05", mancanti.to_dict()); print("con prezzo", con.to_dict())
