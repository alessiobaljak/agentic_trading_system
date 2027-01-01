"""Solo prezzi, nessun rendimento: nei giorni dopo i primi 7, quanto la coppia abbinata si allontana dal contratto."""
import numpy as np
import pandas as pd
from research.programma7 import trecentosessantacinquesima as t

p, giorni = t.pannello()
btc = p["close"][:, p["simboli"].index("BTCUSDT")]
abb = pd.read_csv("research/programma7/risultati_trecentosessantacinquesima/abbinamenti.csv")
righe = []
for r in abb[abb.accettata].itertuples():
    j = p["simboli"].index(r.colonna)
    molt = dict(t.sigle(r.colonna))[r.coppia[:-3]]
    d = pd.read_csv(t.DATI / f"{r.coppia}.csv.gz")
    i = d.giorno.to_numpy(int) - int(giorni[0])
    rap = d.chiusura_btc.to_numpy() * btc[i] * molt / p["close"][i, j]
    vivo = (p["quote_volume"][i, j] > 0) & (d.volume_btc.to_numpy() > 0)
    fuori = int(((rap[vivo] < 0.8) | (rap[vivo] > 1.25)).sum())
    if fuori:
        righe.append((r.colonna, r.coppia, fuori, int(vivo.sum())))
print(len(righe), "colonne con giorni fuori da 0,8-1,25;", sum(x[2] for x in righe), "giorni-moneta")
for x in sorted(righe, key=lambda x: -x[2])[:12]:
    print(*x)
