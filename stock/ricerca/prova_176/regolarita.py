"""Regolarita contro guadagno: quota fissa del conto nella V2 (elenchi completi, prezzo peggiore, 0,01% per lato, azioni non intere), il resto a interesse. Uso: python3 -m stock.ricerca.prova_176.regolarita"""
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, prudente
R=[]
for et,f in TAV.items():
    Z=prudente(pd.read_parquet(f)); x=Q.rend(Q.posizioni(Z,Z.V2,25),25,extra=1e-4); c=pd.Series(np.asarray(contanti_giornalieri(x.index)),index=x.index).ffill().fillna(0)
    for q in (.05,.1,.2,.3,.5,1):
        r=q*x+c*(1-q/2); v=(1+r).cumprod(); m=(1+r).groupby(r.index.to_period('M')).prod()-1; a=(1+r).groupby(r.index.year).prod()-1
        R.append(dict(et=et,quota=q,annuo=100*(v.iloc[-1]**(252/len(r))-1),giorni=100*(r>0).mean(),mesi=100*(m>0).mean(),discesa=100*(v/v.cummax()-1).min(),peggiore=100*r.min(),anno_peggiore=100*a.min(),soli_interessi=100*((1+c).prod()**(252/len(c))-1)))
print(pd.DataFrame(R).round(1).to_string())
