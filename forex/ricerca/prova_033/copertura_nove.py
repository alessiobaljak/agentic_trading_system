"""Prova 033: giorni in cui almeno una delle nove coppie non ha il prezzo delle 11:59, per anno (solo dati)."""
import numpy as np
from forex.ricerca.prova_033 import motore as m

manca = np.column_stack([m.estratti(m.coppia_di(v)[0])["sig"].isna() for v in m.NOVE]).any(axis=1)[m.N0:]
print({int(a): int(manca[m.CAL.year == a].sum()) for a in range(2016, 2025)}, int(manca.sum()))
