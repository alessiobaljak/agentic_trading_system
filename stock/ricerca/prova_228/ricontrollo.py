"""Ricontrollo indipendente della V1 senza spese (altro calcolo) e del segnale senza sguardo avanti. Non aggiunge varianti."""
import numpy as np
import pandas as pd
import dati
import prova as P

p = dati.carica()
giorni, dec = P.calendario(p)
d = P.segnali(p, dec)
stato = pd.Series(d, index=list(dec)).reindex(giorni).ffill().astype(bool)
prima = stato.shift(1).fillna(stato.iloc[0]).astype(bool)
g = []
for i, giorno in enumerate(giorni):
    nuovo = p["XLU" if stato.iloc[i] else "VTI"]; vecchio = p["XLU" if prima.iloc[i] else "VTI"]
    j = nuovo.index.get_loc(giorno)
    if i == 0:
        g.append(nuovo.AdjClose.iloc[j] / nuovo.AdjOpen.iloc[j])
    elif stato.iloc[i] == prima.iloc[i]:
        g.append(nuovo.AdjClose.iloc[j] / nuovo.AdjClose.iloc[j - 1])
    else:
        g.append(vecchio.AdjOpen.iloc[j] / vecchio.AdjClose.iloc[j - 1] * nuovo.AdjClose.iloc[j] / nuovo.AdjOpen.iloc[j])
x, o = P.simula(p, giorni, dec, d, "V1", spese=False)
print("scarto massimo giornaliero fra i due calcoli", float(np.abs(x.to_numpy() - (np.array(g) - 1)).max()))
print("cambi", len(o) - 1, "cambi dal segnale", int((np.diff(d.astype(int)) != 0).sum()))
# senza sguardo avanti: il segnale ricalcolato con i dati troncati al giorno della decisione è identico
diversi = 0
for k, (giorno, ultima) in enumerate(dec.items()):
    assert ultima < giorno
    q = {s: p[s].loc[:ultima] for s in ("XLU", "VTI")}
    diversi += bool(P.segnali(q, {giorno: ultima})[0]) != bool(d[k])
print("segnali diversi con dati troncati", diversi)
