import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from forex.ricerca.prova_087 import base as b, segnali as s, motore as mo, prezzi as pr
from forex.ricerca import anni_di_ricerca as ar, esame, spese
g=ar.calendario()
zA=s.tipico(s.EUROPA); zB=s.tipico(s.AMERICA); PR={v:s.tipico(l) for v,l in s.PROPRI.items()}
def vola(c,n=120):
    o=pr.ore(c); p=o[8].fillna(o["dopo8"]); return p.pct_change(fill_method=None).rolling(n,min_periods=60).std().shift(1).reindex(g,method="ffill")
def quote(sig,c,tetto=2.0):
    """posizione sulla coppia c: segnale tagliato diviso per l'oscillazione della coppia (rischio unitario 1% al giorno)"""
    return b.noti(sig.dropna(),g).clip(-tetto,tetto).fillna(0)/vola(c)*.01
def val(nome,w,pr_=True,**k):
    x=mo.conto(w,**k); y=x["serie"]; a=(1+y).groupby(y.index.year).prod()-1; eq=(1+y).cumprod(); n=esame.giorni_efficaci(y.to_numpy())
    if pr_: print(f"{nome:34s} anno {100*(eq.iloc[-1]**(260/len(y))-1):5.1f} sh {esame.sharpe(y):5.2f} t {esame.sharpe(y)*(n/260)**.5:5.2f} vol {y.std()*26000**.5*10**.5/10**.5:4.1f} disc {100*(eq/eq.cummax()-1).min():6.1f} mesi {esame.mesi_in_guadagno(y):3.0f} |"," ".join(f"{100*v:5.1f}" for v in a),f"| lordo {100*x['lordo'].sum().sum()/5:5.1f} spese {100*x['spese'].sum().sum()/5:4.1f} int {100*(x['interessi_pagati']+x['interessi_incassati']).sum().sum()/5:5.1f} op {len(x['operazioni'])} leva {x['leva_massima']:.1f}"); 
    return x
