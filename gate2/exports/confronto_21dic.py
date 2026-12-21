# Confronto del 21 dic 2026: ricerca G1, G1N (300% dall'8 dic) e F5 (pesi lunedi 14 dic) sul pannello fino al 18 dic.
# Uso (radice del repo): python3 gate2/exports/confronto_21dic.py <uscita.json>
import sys, json; sys.path.insert(0,'.')
import numpy as np
from research.programma6 import seconda as sc
from research.programma6.paper import aggiorna as ag
from research.programma7.revisione_g1n import nucleo as n
pan=sc.pannello(); st=ag.applica_stima(pan); t0=pan["t0"]; T=pan["close"].shape[0]; fin=t0+T-1
print("ultimo giorno", sc.data(int(fin)), "stima", len(st))
ini=sc.giorno(2026,10,23); giorni=np.arange(ini,fin+1); idx=giorni-t0
U=n.universo_giorni(pan,idx); W,WN,_=n.pesi(pan,idx,U)
R=n.ritorni_tenuta(pan["open"],pan["close"]); F=pan["funding"]
costo=np.array([n.costo_di(s) for s in pan["simboli"]])
k8=int(sc.giorno(2026,12,8)-ini); out={}
for nome,WW in (("G1",W),("G1N",WN)):
    W3=WW.copy(); W3[k8:]*=1.5
    lordo,sp,fu,D=n.variazioni(W3,R[idx],F[idx],costo)
    spm=np.abs(D)@np.full(len(costo),n.MAKER)
    for k,g in enumerate(giorni):
        d=sc.data(int(g))
        if d>="2026-12-07": out.setdefault(nome,{})[d]=dict(lordo=float(lordo[k]),sp_mercato=float(sp[k]),sp_limite=float(spm[k]),funding=float(fu[k]),turnover=float(np.abs(D[k]).sum()),lordo_pesi=float(np.abs(W3[k]).sum()),pesi={pan["simboli"][j]:float(W3[k][j]) for j in np.flatnonzero(W3[k])})
pj=json.load(open('research/programma6/paper/paper.json'))['adesso']['F5']
sim=pan["simboli"]; w0=np.zeros(len(sim)); manc=[]
for lato in ('long','short'):
    for s,v in pj[lato].items():
        if s in sim: w0[sim.index(s)]=v
        else: manc.append(s)
print("F5 lunedi",pj['lunedi'],"somma|w|",abs(w0).sum(),"lunghi",(w0>0).sum(),"corti",(w0<0).sum(),"mancanti",manc)
f5={}; x=w0.copy(); a=int(sc.giorno(2026,12,14)-t0)
for g in range(a,T):
    l=float(x@R[g]); fu5=float(x@F[g]); net=l-fu5
    f5[sc.data(int(t0+g))]=dict(lordo=l,funding=fu5,netto=net,pesi_lordi=float(np.abs(x).sum()))
    x=x*(1+R[g])/(1+net)
out['F5_pesi_14dic']=f5; out['F5_pesi']={sim[j]:float(w0[j]) for j in np.flatnonzero(w0)}; out['F5_mancanti']=manc
json.dump(out,open(sys.argv[1],'w'),indent=0,default=float)
for nome in("G1","G1N"):
    for d,v in out[nome].items():
        if d>="2026-12-07": print(nome,d,{a:round(b*100,3) for a,b in v.items() if a in("lordo","sp_limite","funding","turnover","lordo_pesi")})
for d,v in f5.items(): print('F5',d,{a:round(b*100,3) for a,b in v.items()})
