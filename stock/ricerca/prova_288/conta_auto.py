"""Conto dei legami automatici (senza tabella a mano) fra le prime 50 quotate di ogni anno. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_288.conta_auto"""
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_288 import legami as L
L.MANO=Path('/nessuna_tabella')                       # solo legami automatici (nota della sessione)
U=pd.read_parquet(L.P/'universo.parquet')
d=L.lega(L.moduli(),U)
t=L.spese(d); t['nucleo']=t.nome.map(L.nucleo)
d=d[~d['sub']]
q=pd.read_csv(L.TAB/'quotate.csv')
for a in range(2015,2024):
    g=t[t.anno==a].sort_values('spesa',ascending=False); l=g.head(50)
    x=g[g.nucleo.isin(set(q.nucleo[q.anno==a]))].head(50)
    y=d[d.anno==a]; altro=sorted(set(q.nucleo[q.anno==a])&set(y.nucleo)-set(g.nucleo))
    print(a,'auto',int(x.cik.notna().sum()),'su',len(x),'| letterale',int(l.cik.notna().sum()),'| mancano:',', '.join(x.nucleo[x.cik.isna()]),'| sotto altro nome:',', '.join(altro))
# i legami creati dalle due regole: 30 a caso con seme 288, da leggere a mano
n=d[d.come.isin(['parola tolta','simbolo'])][['nucleo','cik','come']].drop_duplicates(['nucleo','cik']).sort_values(['nucleo','cik'])
nomi=U.sort_values('anno').drop_duplicates('cik',keep='last').set_index('cik')
print('legami nuovi diversi:',len(n),n.come.value_counts().to_dict())
for r in n.sample(min(30,len(n)),random_state=288).itertuples():
    print(' ',r.come[0],r.nucleo,'->',nomi.nome[int(r.cik)],f'({nomi.simbolo[int(r.cik)]})')
