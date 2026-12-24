"""Prova 163, parte D: la riga regolarità-guadagno con la versione finale della notte (176 V2), quota del conto dosata sul passato. Il 2025-2026 è già visto.
Uso: python3 -m stock.ricerca.prova_163.parte_d"""
import numpy as np, pandas as pd
from stock.ricerca.prova_163.parte_b import fonti, combina, riga
R='/home/user/agentic_trading_system/stock/ricerca/prova_176/risultati/'
X,c,spy=fonti(); t=pd.concat([pd.read_csv(R+f'serie_v2_{e}.csv',index_col=0,parse_dates=True)['V2 tutti 25, corti possibili'] for e in ('sviluppo','chiuso')]); t=t[~t.index.duplicated()]; X=pd.DataFrame({'V2':t.reindex(X.index).shift(1)}); T={}
for tr in (.0025,.005,.01,.02,.04,.08,.12):
    x,W=combina(X,c,tr,ini='2019-01-02')
    for et,(i,f) in {'2019-2024':('2019','2024'),'2025-2026':('2025','2026')}.items(): T[(et,f'{100*tr:g}%')]={**riga(x.loc[i:f],c.loc[x.index].loc[i:f],spy),'peso':W['V2'].loc[i:f].mean()}
T=pd.DataFrame(T).T.sort_index(); T.to_csv('/home/user/agentic_trading_system/stock/ricerca/prova_163/risultati/tabella_v2.csv'); print(T.round(2).to_string())
