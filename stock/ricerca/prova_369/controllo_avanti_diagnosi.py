"""Quali righe e quali mattoni prima del taglio cambiano, e perché. Nessun rendimento."""
import pickle, sys
import mattoni as MT
import numpy as np, pandas as pd
from controllo_avanti import righe

taglio = sys.argv[1]; T = pd.Timestamp(taglio)
B0 = pickle.load(open(MT.D + "p369/tmp/blocco_S.pkl", "rb"))
MT.GUASTO_SPY = taglio
S = MT.blocco_S(taglio)
r0, r1 = righe(B0, T), righe(S, T)
m = (r0.drop(columns="med") != r1.drop(columns="med"))
x = m.any(axis=1)
print("righe diverse", int(x.sum()), "colonne diverse:", {(B0["nomi"][k] if isinstance(k, int) else k): int(m[k].sum()) for k in m.columns if m[k].any()})
print("serie:", r0.col[x].value_counts().to_dict())
from stock.ricerca import rettifiche
E = pd.read_csv(rettifiche.ELENCO, keep_default_na=False)
s = {c.split("~")[0] for c in r0.col[x]}
print(E[E.simbolo.isin(s)][["simbolo", "giorno", "fattore"]].to_string(index=False))
