"""Conto dei legami automatici (senza tabella a mano) fra le prime 50 quotate di ogni anno. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_288.conta_auto"""
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_288 import legami as L
L.MANO=Path('/nessuna_tabella')                       # solo legami automatici (nota della sessione)
U=pd.read_parquet(L.P/'universo.parquet')
t=L.spese(L.lega(L.moduli(),U)); t['nucleo']=t.nome.map(L.nucleo)
q=pd.read_csv(L.TAB/'quotate.csv')
for a in range(2015,2024):
    g=t[t.anno==a].sort_values('spesa',ascending=False); l=g.head(50)
    x=g[g.nucleo.isin(set(q.nucleo[q.anno==a]))].head(50)
    print(a,'auto',int(x.cik.notna().sum()),'su',len(x),'| letterale',int(l.cik.notna().sum()),'| mancano:',', '.join(x.nucleo[x.cik.isna()]))
