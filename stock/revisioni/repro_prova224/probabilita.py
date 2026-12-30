import sys; sys.dont_write_bytecode=True
sys.path[:0]=['/home/user/agentic_trading_system']
import pandas as pd, numpy as np
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
X=pd.read_csv('/home/user/agentic_trading_system/stock/insieme/risultati_224/serie.csv.gz',index_col=0,parse_dates=True); c=contanti_giornalieri(X.index); spy=X.SPY
sd=[E.sharpe(X[v]-spy) for v in 'ABC']; s=[E.sharpe(X[v]-c) for v in 'ABC']; print('Sharpe differenze',np.round(sd,3))
for n in (3,29,100):
    a=E.esame(X.A,confronto=spy,contanti=c,sharpe_versioni=s,n_versioni=n); b=E.esame(X.A-spy,sharpe_versioni=sd,n_versioni=n); print(n,'p_a',round(a['confronto_spy']['probabilita_di_battere_lo_spy'],3),'p_b',round(b['esame']['sconto']['probabilita'],3),'sconto intero',round(a['esame']['sconto']['probabilita'],3),giudizio(a)['scritta'])
m=E.esame(X.migliore,confronto=spy,contanti=c,sharpe_versioni=s,n_versioni=3); print('VIX sola t',round(m['in_vigore']['t_robusto'],2),'p_a',round(m['confronto_spy']['probabilita_di_battere_lo_spy'],3),giudizio(m)['scritta'],giudizio(m)['anni_in_perdita'])
d=X.A-X.U; print('A-U per anno',(d.groupby(d.index.year).mean()*25200).round(1).to_dict())
b=X.index.isin(pd.to_datetime([])); 
from math import sqrt
y=(X.A-c); dn=y[y<0]; print('Sortino A',round(y.mean()/np.sqrt((np.minimum(y,0)**2).mean())*sqrt(252),2),'giorni positivi',round((X.A>0).mean(),3))
g=np.random.default_rng(224); n=len(X); D=[]
for _ in range(2000):
    i=np.concatenate([np.arange(k,k+20)%n for k in g.integers(0,n,n//20+1)])[:n]; D.append([(1+X[v].to_numpy()[i]).prod()**(252/n)-1 for v in ('A','U','migliore','SPY')])
D=np.array(D); print('blocchi da 20 giorni: A sopra SPY',(D[:,0]>D[:,3]).mean(),'A sopra U',(D[:,0]>D[:,1]).mean(),'A sopra VIX',(D[:,0]>D[:,2]).mean(),'A-SPY 5-95%',np.percentile(D[:,0]-D[:,3],[5,95]).round(3))
