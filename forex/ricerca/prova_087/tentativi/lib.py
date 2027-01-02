"""Mattoni dei tentativi della prova 87. Si lanciano con PYTHONPATH=.:forex/ricerca/prova_087/tentativi python3 forex/ricerca/prova_087/tentativi/rN.py"""
import numpy as np, pandas as pd, sys
from forex.ricerca.prova_087 import base as b, flussi as fl, prezzi as pr
from forex.ricerca import anni_di_ricerca as ar, spese
G9=b.G9; ALTRE="PLN HUF CZK MXN ZAR TRY SGD".split(); V16=G9+ALTRE
def R():
    """rendimenti di V da T 8:05 a T+1 8:05, in dollari, con interessi (senza margine)"""
    p=b.rendimenti_valute().ffill(limit=3); p=p[b.prezzi.ore("EURUSD")[8].reindex(p.index).notna()]
    r=p.shift(-1)/p-1
    t=ar.tassi().reindex(p.index,method="ffill"); nn=pd.Series(p.index).diff().shift(-1).dt.days.fillna(1).to_numpy()
    c=pd.DataFrame({v:(t[v]-t["USD"])*nn/360 for v in p.columns},index=p.index)
    return r.fillna(0)+c.fillna(0), p
def RB():
    """idem ai cambi BCE dal 1999 (senza interessi)"""
    p=b.bce().ffill(limit=3); return p.shift(-1)/p-1, p
def sh(x,da=None,a=None):
    x=x.loc[da:a].dropna(); return x.mean()/x.std()*260**.5 if len(x)>50 and x.std()>0 else np.nan
def anni(x): return x.groupby(x.index.year).apply(lambda v: v.mean()/v.std()*260**.5 if v.std()>0 else np.nan).round(2)
def xs(s):
    """pesi dollaro-neutri: ranghi centrati, somma dei valori assoluti 1"""
    k=s.rank(axis=1); w=k.sub(k.mean(axis=1),axis=0); return w.div(w.abs().sum(axis=1),axis=0).fillna(0)
from functools import lru_cache
@lru_cache(None)
def PO():
    """prezzo in dollari della valuta per ora di Londra: dict ora -> T×v, buchi riempiti in avanti"""
    g=b.rendimenti_valute().index; g=g[pr.ore("EURUSD")[8].reindex(g).notna()]; out={}
    P={}
    for v,(c,s_) in b.CONTRO.items():
        t=(pr.ore(c)[list(range(24))]**s_).reindex(g); P[v]=pd.DataFrame(t.stack(future_stack=True).ffill().to_numpy().reshape(len(g),24),index=g,columns=range(24))
    return g,P
def tab(d): print(pd.DataFrame(d).round(2).to_string())
def periodi(x): return [sh(x,"2013","2015"),sh(x,"2016","2018"),sh(x,"2019","2020"),sh(x,"2016","2020")]

# i raggruppamenti dei primi tentativi (r1-r16)
GRUPPI={"AUD":["EWA"],"CAD":["EWC"],"SEK":["EWD"],"CHF":["EWL"],"GBP":["EWU","EWUS"],"JPY":["EWJ","SCJ"],"NZD":["ENZL"],"NOK":["ENOR"],"DKK":["EDEN"],"MXN":["EWW"],"ZAR":["EZA"],"PLN":["EPOL"],"TRY":["TUR"],"SGD":["EWS"],"HKD":["EWH"],"EUR":["EZU","EWG","EWQ","EWI","EWP","EWN","EWO","EWK","EFNL","FEZ"]}
@lru_cache(None)
def per_valuta(): f,p=b.dollari_e_patrimonio(); return tuple(pd.DataFrame({v:t[[x for x in n if x in t.columns]].sum(axis=1,min_count=1) for v,n in GRUPPI.items()}) for t in (f,p))
def rapporto(f,p,giorni): return f.rolling(giorni,min_periods=giorni).sum()/p.rolling(giorni,min_periods=giorni).mean()
from forex.ricerca.prova_087 import segnali as _s
_s.per_valuta,_s.rapporto=per_valuta,rapporto
