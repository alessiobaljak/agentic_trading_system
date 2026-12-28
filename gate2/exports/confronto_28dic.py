# Confronto del 28 dic 2026: ricerca G1 (300% dall'8 dic) e F5 con la tendenza e il tetto al 50% (pesi del lunedi 21 e 28) sul pannello.
# Solo letture del pannello. Uso (radice del repo): python3 gate2/exports/confronto_28dic.py gate2/exports/ricalcolo_2026-12-28.json
import sys, json; sys.path.insert(0,'.')
import numpy as np
from research.programma6 import seconda as sc, terza as te, sesta as se, ottava as ot, ventiquattresima as vq
from research.programma6.paper import aggiorna as ag
from research.programma7.revisione_g1n import nucleo as n
from bot.portafoglio import f5
pan=sc.pannello(); st=ag.applica_stima(pan); t0=pan["t0"]; T=pan["close"].shape[0]; fin=t0+T-1
print("ultimo giorno", sc.data(int(fin)), "monete con stima", len(st))
sim=pan["simboli"]; R=n.ritorni_tenuta(pan["open"],pan["close"]); F=pan["funding"]
costo=np.array([n.costo_di(s) for s in sim])
out={"ultimo":sc.data(int(fin)),"G1":{},"F5TB":{}}
ini=sc.giorno(2026,10,23); giorni=np.arange(ini,fin+1); idx=giorni-t0
U=n.universo_giorni(pan,idx); W,_,_=n.pesi(pan,idx,U)
W3=W.copy(); W3[int(sc.giorno(2026,12,8)-ini):]*=1.5
lordo,sp,fu,D=n.variazioni(W3,R[idx],F[idx],costo); spm=np.abs(D)@np.full(len(costo),n.MAKER)
for k,g in enumerate(giorni):
    d=sc.data(int(g))
    if d>="2026-12-14": out["G1"][d]=dict(lordo=float(lordo[k]),sp_limite=float(spm[k]),funding=float(fu[k]),turnover=float(np.abs(D[k]).sum()),
        pesi={sim[j]:float(W3[k][j]) for j in np.flatnonzero(W3[k])})
# F5: stessa costruzione di aggiorna.f2_e_c1 (F5_adesso), per il lunedi scelto
ps=te.pannello_settimane(pan,log=lambda x:None); li=ps["lunedi"]-t0
S7=se.funding_7(pan,li)
sig5=ot.sigma_30(pan,li); ct5=np.where(np.isfinite(sig5),-S7,np.nan)
C=pan["close"]
for lun in ("2026-12-21","2026-12-28"):
    m=int(sc.giorno(*map(int,lun.split('-')))-t0)
    if m>T: print("mancano i dati per",lun); continue
    s7=np.cumsum(F,axis=0)[m-1]-np.cumsum(F,axis=0)[m-8]
    sig=ot.sigma_30(pan,np.array([m]))[0]
    Um=np.zeros((1,len(sim)),bool)
    Um[0,[sim.index(x) for x in ag.posizioni_settimana(pan,m,np.zeros(len(sim)),False,universo=True)]]=True
    prima=li<m
    w=vq.pesi_banda(np.vstack([ct5[prima],np.where(np.isfinite(sig),-s7,np.nan)[None]]),np.vstack([ps["U"][prima],Um]),np.vstack([sig5[prima],sig[None]]))[-1]
    pesi={sim[j]:float(w[j]) for j in np.flatnonzero(w)}
    ch={s:{d:float(C[d,sim.index(s)]) for d in range(m-40,m)} for s in pesi}
    sg={s:f5.sigma_30(ch[s],m) for s in pesi}; tend={s:f5.tendenza_20(ch[s],m) for s in pesi}
    nuovi,info=f5.filtro_tendenza(pesi,sg,tend,"s"); nuovi,cont=f5.tetto_per_moneta(nuovi,0.5,1.5)
    q={s:v*1.5 for s,v in nuovi.items()}
    out["F5TB"][lun]=dict(pesi=q,base={s:v*1.5 for s,v in pesi.items()},info=info,contanti=cont["contanti"] if "contanti" in cont else cont)
    print(lun,"F5 base",sum(v>0 for v in pesi.values()),sum(v<0 for v in pesi.values()),"tendenza+tetto",sum(v>0 for v in q.values()),sum(v<0 for v in q.values()),"lordo",round(sum(map(abs,q.values()))*100,1),info)
# settimana 21-27 di F5TB coi pesi del 21 (lasciati correre), senza spese
if "2026-12-21" in out["F5TB"]:
    x=np.zeros(len(sim))
    for s,v in out["F5TB"]["2026-12-21"]["pesi"].items(): x[sim.index(s)]=v
    out["F5TB_giorni"]={}
    for g in range(int(sc.giorno(2026,12,21)-t0),min(T,int(sc.giorno(2026,12,28)-t0))):
        l=float(x@R[g]); fu5=float(x@F[g]); net=l-fu5
        out["F5TB_giorni"][sc.data(int(t0+g))]=dict(lordo=l,funding=fu5,netto=net)
        x=x*(1+R[g])/(1+net)
json.dump(out,open(sys.argv[1],'w'),indent=0,default=float)
for d,v in out["G1"].items(): print("G1",d,{a:round(v[a]*100,3) for a in ("lordo","sp_limite","funding","turnover")})
for d,v in out.get("F5TB_giorni",{}).items(): print("F5TB",d,{a:round(b*100,3) for a,b in v.items()})
