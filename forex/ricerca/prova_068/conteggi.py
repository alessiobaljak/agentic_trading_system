"""Prova 068: controllo dei dati e conteggio dei segnali, senza esiti. Uso: python3 -m forex.ricerca.prova_068.conteggi [inizio] [fine]"""
import sys, numpy as np, pandas as pd
from forex.ricerca.prova_068.motore import *

righe = []
for c in (GRUPPO + ALTRE)[int(sys.argv[1]):int(sys.argv[2])]:
    P = carica(c); anni = pd.to_datetime(P["t"], unit="m").year
    for v in "ABC":
        S, (gio, comp) = segnali_versione(P, v)
        if v == "C": S = S[S[:, 5] <= 75]
        S = S[S[:, 1] != SPECIALE]
        i = np.minimum(np.searchsorted(P["t"], S[:, 0].astype(np.int64)), len(P["t"]) - 1); dist = np.abs(S[:, 3] - S[:, 4]) / S[:, 4]; d = P["d0"][i]
        righe.append(dict(coppia=c, versione=v, segnali=len(S), giorni=gio, campo_completo=comp, distanza=np.median(dist), differenza=np.median(d),
                          stretta=float((dist < 2 * d).mean()), spesa_R=np.median(d / dist), minimo_minuti_anno=int(pd.Series(anni[anni >= 2016]).value_counts().min()), anni=int(len(set(anni[anni >= 2016])))))
f = TMP + "conteggi.csv"
import os
pd.DataFrame(righe).to_csv(f, mode="a", header=not os.path.exists(f), index=False)
print(len(righe), "righe")
