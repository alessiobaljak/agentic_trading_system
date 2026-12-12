"""Prova 199 (CENTONOVANTANOVESIMA.md): SOLO il cancello 0 (conteggio dei casi nello sviluppo, nessun rendimento). Il calcolo non e' stato eseguito: casi sotto il minimo di 60.
Uso: python3 -m research.programma7.centonovantanovesima"""
import numpy as np, pandas as pd
from collections import Counter
from research.programma6 import annunci as an, seconda as sc
from research.programma7 import quarantatreesima as q7
from research.src import vault
pan=vault.pannello_sviluppo(); t0=pan["t0"]
ok=np.isfinite(pan["close"]); primo=ok.argmax(axis=0)+t0; V=np.nan_to_num(pan["quote_volume"])
fine=(vault.GIORNO_FINE+1)*86400000
ev=[("E1",)+x for x in an.eventi_monitoraggio() if x[0]<fine]+[("E2",)+x for x in an.eventi_rimozione() if x[0]<fine]
ev.sort(key=lambda x:x[1])
rows=[];tolti=Counter();visti=set()
for g,ms,ann,sig in ev:
    p=an.perpetuo(sig,pan["simboli"])
    if not p or p in("BTCUSDT","ETHUSDT") or p in sc.ESCLUSI: tolti["senza perpetuo/BTC/ETH/esclusi"]+=1;continue
    if (ann,p) in visti: tolti["doppio"]+=1;continue
    j=pan["simboli"].index(p); d=ms//86400000
    if not ok[:,j].any() or primo[j]>d-30: tolti["perpetuo < 30 giorni"]+=1;continue
    if V[d-1-t0,j]<=0: tolti["volume zero"]+=1;continue
    visti.add((ann,p))
    nv=q7.nascita_vera(V[:,j],t0,int(primo[j]),d)
    rows.append(dict(g=g,ms=ms,p=p,d=int(d),anno=pd.Timestamp(ms,unit="ms").year,nv=nv>d-30))
df=pd.DataFrame(rows); print("tolti",dict(tolti))
print(df.groupby(["g","anno"]).size().unstack(0))
print("monete diverse",df.p.nunique(),"; dopo nascita_vera scartati",int(df.nv.sum()))
# E1/E2 entro 14 giorni stessa moneta; stesso gruppo entro 14 giorni
df=df.sort_values("ms"); gg=0;ss=0;ee=Counter()
for p,x in df.groupby("p"):
    x=x.sort_values("ms")
    for (a,b) in zip(x.itertuples(),list(x.itertuples())[1:]):
        if b.ms-a.ms<14*86400000:
            ee["E1-E2 misto" if a.g!=b.g else "stesso gruppo "+a.g]+=1
print("coppie <14gg",dict(ee))
print("annunci dopo 2024-12-22 (operazione oltre il 31/12)",int((df.d>vault.GIORNO_FINE-8).sum()))
for lab,da in (("dal 2022",sc.giorno(2022,1,1)),("dal 2021",0)):
    s=df[df.d>=da]; print(lab,len(s),"monete",s.p.nunique(),dict(s.g.value_counts()))
