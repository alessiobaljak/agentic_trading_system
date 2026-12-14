# Confronto del 14 dic 2026: G1 della ricerca al 300% (pesi x1,5 dall'8 dic), pesi paper contro ricerca, F5 della ricerca (pesi del 7 dic).
# Uso (radice del repo): python3 gate2/exports/confronto_14dic.py <uscita.json>
import sys, json, re; sys.path.insert(0,'.')
import numpy as np
from research.programma6 import seconda as sc
from research.programma6.paper import aggiorna as ag
from research.programma7.revisione_g1n import nucleo as n
pan=sc.pannello(); st=ag.applica_stima(pan); t0=pan["t0"]; T=pan["close"].shape[0]; fin=t0+T-1
print("ultimo giorno pannello", sc.data(int(fin)), "monete con stima", len(st))
ini=sc.giorno(2026,10,23); giorni=np.arange(ini,fin+1); idx=giorni-t0
U=n.universo_giorni(pan,idx); W,WN,_=n.pesi(pan,idx,U)
R=n.ritorni_tenuta(pan["open"],pan["close"]); F=pan["funding"]
costo=np.array([n.costo_di(s) for s in pan["simboli"]])
k8=int(sc.giorno(2026,12,8)-ini)
W3=W.copy(); W3[k8:]*=1.5
lordo,sp,fu,D=n.variazioni(W3,R[idx],F[idx],costo)
spm=np.abs(D)@np.full(len(costo),n.MAKER)
out={}
for k,g in enumerate(giorni):
    out[sc.data(int(g))]=dict(lordo=lordo[k],sp_mercato=sp[k],sp_limite=spm[k],funding=fu[k],turnover=float(np.abs(D[k]).sum()),
      pesi={pan["simboli"][j]:float(W3[k][j]) for j in np.flatnonzero(W3[k])})
# F5: pesi del lunedi 7 dic da paper.json, tenuti 7-11 dic con deriva
pj=json.load(open('research/programma6/paper/paper.json'))['adesso']['F5']
sim=pan["simboli"]; w0=np.zeros(len(sim)); mancanti=[]
for lato in ('long','short'):
    for s,v in pj[lato].items():
        if s in sim: w0[sim.index(s)]=v
        else: mancanti.append(s)
f5={}; x=w0.copy()
a=int(sc.giorno(2026,12,7)-t0)
for g in range(a,T):
    l=float(x@R[g]); fu5=float(x@F[g]); net=l-fu5
    f5[sc.data(int(t0+g))]=dict(lordo=l,funding=fu5,netto=net,pesi_lordi=float(np.abs(x).sum()))
    x=x*(1+R[g])/(1+net)
out['F5_ricerca_pesi_7dic']=f5; out['F5_mancanti_nel_pannello']=mancanti
json.dump(out,open(sys.argv[1],'w'),indent=0,default=float)
for d,v in out.items():
    if isinstance(v,dict) and d>="2026-12-01" and 'lordo' in v and d[:2]=='20': print(d,{a:round(b*100,3) for a,b in v.items() if a in("lordo","sp_mercato","sp_limite","funding","turnover")})
print('F5',{d:{a:round(b*100,3) for a,b in v.items()} for d,v in f5.items()}, 'mancanti',mancanti)
