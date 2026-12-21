# Parita' del filtro della tendenza (prova 275, modi s e m): funzioni del bot (f5.py) contro la ricerca (duecentosettantacinquesima.py), pannello fino al 18 dic.
# Uso: python3 gate2/exports/parita_tendenza_21dic.py
import sys; sys.path.insert(0,'.')
import numpy as np
from research.programma6 import seconda as sc
from research.programma7.revisione_g1n import nucleo as n
from research.programma7 import duecentosettantacinquesima as r275
from bot.portafoglio import f5
pan=sc.pannello(); t0=pan["t0"]; T=pan["close"].shape[0]; sim=pan["simboli"]; C=np.asarray(pan["close"],float)
fin=t0+T-1; giorni=np.arange(fin-59,fin+1); idx=giorni-t0
U=n.universo_giorni(pan,idx); W,WN,_=n.pesi(pan,idx,U)
tend=r275.tendenze(pan,idx)["T1"]
# sigma come il bot
sig=np.full(W.shape,np.nan)
chius={j:{int(t0+i):C[i,j] for i in range(T)} for j in range(len(sim))}
mx={'tend':0,'s':0.0,'m':0.0}; nt=0; nonzero_tolte=0
for k,g in enumerate(giorni):
    m=int(g)
    pesi={sim[j]:float(W[k,j]) for j in np.flatnonzero(W[k])}
    if not pesi: continue
    tb={s:f5.tendenza_20(chius[sim.index(s)],m) for s in pesi}
    for s in pesi:
        nt+=1
        if tb[s]!=int(tend[k,sim.index(s)]): mx['tend']+=1
    sg={s:f5.sigma_30(chius[sim.index(s)],m) for s in pesi}
    for j in np.flatnonzero(W[k]): sig[k,j]=sg[sim[j]]
    for modo in ('s','m'):
        nuovi,info=f5.filtro_tendenza(pesi,sg,tb,modo)
        out,_=r275.pesi_sm(W[k:k+1],sig[k:k+1],tend[k:k+1],modo)
        v=np.zeros(len(sim))
        for s,w in nuovi.items(): v[sim.index(s)]=w
        mx[modo]=max(mx[modo],float(np.abs(v-out[0]).max()))
    nonzero_tolte+=sum(1 for s in pesi if s not in nuovi)
print('giorni',len(giorni),'tendenze confrontate',nt,'tendenze diverse',mx['tend'],'scarto massimo pesi s',mx['s'],'m',mx['m'],'monete tolte dal filtro in modo m/s (ultimo ciclo)',nonzero_tolte)
