"""Guarda la forma dei dati (nessun rendimento): barre, legame, titoli, SPY, interessi."""
import sys, pandas as pd, numpy as np
sys.path.insert(0, '/home/user/agentic_trading_system')
from stock.ricerca import serie_complete as S

p = S.barre(['col', 'simbolo', 'data', 'dollari', 'o_a', 'c_a', 'c_r'])
L = pd.read_parquet(S.LEGAME)
print(len(p), p.col.nunique(), p.data.min().date(), p.data.max().date(), 'dollari=0:', int((p.dollari <= 0).sum()), 'o_a vuoto', int(p.o_a.isna().sum()))
for s in sys.argv[1:]:
    x = p[p.simbolo == s]
    for col, g in x.groupby('col'):
        print(s, col, g.data.min().date(), g.data.max().date(), len(g), sorted(L[L.col == col].cik.unique())[:3])
t = pd.read_csv(S.DATI / 'titoli_alpaca.csv', keep_default_na=False)
print(list(t.columns))
print(open(S.DATI / 'SPY.csv').read(250))
