"""Prova 081: la perdita peggiore dentro il giorno, minuto per minuto, di una ricetta (informa, non decide). `python3 -m forex.ricerca.prova_081.dentro_il_giorno N`.
Ogni coppia si valuta a ogni minuto sul prezzo di vendita; fino alle 16:10 di Londra vale la posizione di ieri, dopo quella nuova. Conto contro la chiusura del giorno prima."""
import sys
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.base import istanti_new_york, tavola

if __name__ == "__main__":
    n = int(sys.argv[1]); s, d, G = rc.ricetta(n); CAL = rc.CAL; us = lambda x: x.tz_convert("UTC").tz_localize(None).values.astype("datetime64[us]").astype("int64"); M = 60_000_000
    inizio = us((CAL + pd.Timedelta(hours=17)).tz_localize("America/New_York")) - 1440 * M; cambio = ((us(istanti_new_york(CAL, rc.ORA)) - inizio) // M)[:, None]; griglia = np.arange(1440)[None, :]; tot = np.zeros((len(CAL), 1440)); ch = tavola("chiusura").ffill().reindex(CAL)
    for c in G["posizione"]:
        pos = G["posizione"][c].to_numpy()
        if not np.any(pos): continue
        m = ar.minuti(c); i = m.index.values.astype("datetime64[us]").astype("int64"); k = np.searchsorted(i, (inizio[:, None] + griglia * M).ravel(), side="right") - 1; p = m.c.to_numpy()[np.maximum(k, 0)].reshape(len(CAL), 1440); pc = ch[c].to_numpy(); ie = np.take_along_axis(p, np.maximum(cambio - 1, 0), 1)[:, 0]
        prima = np.r_[0, pos[:-1]][:, None] * (p / np.r_[pc[0], pc[:-1]][:, None] - 1); dopo = G["prima"][c].to_numpy()[:, None] + (pos * ie / pc)[:, None] * (p / ie[:, None] - 1); tot += np.nan_to_num(np.where(griglia < cambio, prima, dopo))
    spese = (d.differenza + d.scarto).to_numpy()[:, None]; tot = tot + np.where(griglia < cambio, 0, spese); g = pd.Series(tot.min(1), index=CAL); e = (1 + s).cumprod().shift(1).fillna(1.0); cima = (1 + s).cumprod().cummax().shift(1).fillna(1.0); print("perdita peggiore dentro il giorno", g.nsmallest(5).round(4).rename(lambda x: str(x.date())).to_dict()); print("discesa più grande contando i minuti", round(float((e * (1 + g) / cima - 1).min()), 4))
