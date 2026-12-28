# STIMA della notte del 28 dic per F5 con la tendenza e il tetto al 50%: paper (00:10-04:12) e quanto vengono dalle monete che il demo non ha.
# Il pannello finisce al 25: chiusure del 26-27 dai rapporti di Gate.io, funding dal solo 21-25. Prezzi della notte: Gate.io (Binance risponde 451 da qui).
# Uso (radice del repo): python3 gate2/exports/notte_f5tb_28dic.py
import sys, json, time, datetime as dt, urllib.request; sys.path.insert(0,'.')
import numpy as np
from research.programma6 import seconda as sc, terza as te, sesta as se, ottava as ot, ventiquattresima as vq
from research.programma6.paper import aggiorna as ag
from bot.portafoglio import f5
pan=dict(sc.pannello()); ag.applica_stima(pan); t0=pan["t0"]; sim=pan["simboli"]; T=pan["close"].shape[0]
cache={}
def ep(*a): return int(dt.datetime(*a,tzinfo=dt.timezone.utc).timestamp())
def gate(s,interval,a,b):
    k=(s,interval,a,b)
    if k not in cache:
        base=s[:-4]
        for p in ("1000000","1000"):
            if base.startswith(p): base=base[len(p):]; break
        u=f"https://api.gateio.ws/api/v4/futures/usdt/candlesticks?contract={base}_USDT&interval={interval}&from={a}&to={b}"
        try: cache[k]={int(x["t"]):(float(x["o"]),float(x["c"])) for x in json.load(urllib.request.urlopen(u,timeout=10))}
        except Exception: cache[k]={}
        time.sleep(0.1)
    return cache[k]
m=int(sc.giorno(2026,12,28)-t0)
extra=m-T
pos=lambda lun: [sim.index(x) for x in ag.posizioni_settimana(pan,lun,np.zeros(len(sim)),False,universo=True)]
# giorni 26 e 27: copia dell'ultimo giorno, poi le chiusure scalate coi rapporti di Gate per le monete attive
for k,A in list(pan.items()):
    if isinstance(A,np.ndarray) and A.ndim==2 and A.shape[0]==T:
        add=np.repeat(A[-1:],extra,axis=0)
        if k=="funding": add=np.zeros_like(add)
        pan[k]=np.vstack([A,add])
att=np.flatnonzero(np.isfinite(pan["close"][T-1]) & (np.nan_to_num(np.median(pan["quote_volume"][T-30:T],axis=0))>=sc.VOLUME_MIN))
senza=[]
for j in att:
    d=gate(sim[j],"1d",ep(2026,12,25),ep(2026,12,27))
    base=d.get(ep(2026,12,25))
    if not base: senza.append(sim[j]); continue
    for i,day in enumerate((26,27)):
        if ep(2026,12,day) in d: pan["close"][T+i,j]=pan["close"][T-1,j]*d[ep(2026,12,day)][1]/base[1]
ps=te.pannello_settimane(pan,log=lambda x:None); li=ps["lunedi"]-t0; prima=li<m
sig5=ot.sigma_30(pan,li); ct5=np.where(np.isfinite(sig5),-se.funding_7(pan,li),np.nan)
F=pan["funding"]; s7=F[m-7:T].sum(axis=0)*7/(T-(m-7))
sig=ot.sigma_30(pan,np.array([m]))[0]
Um=np.zeros((1,len(sim)),bool); Um[0,pos(m)]=True
w=vq.pesi_banda(np.vstack([ct5[prima],np.where(np.isfinite(sig),-s7,np.nan)[None]]),np.vstack([ps["U"][prima],Um]),np.vstack([sig5[prima],sig[None]]))[-1]
pesi={sim[j]:float(w[j]) for j in np.flatnonzero(w)}
C=pan["close"]; ch={s:{d:float(C[d,sim.index(s)]) for d in range(m-40,m)} for s in pesi}
nuovi,info=f5.filtro_tendenza(pesi,{s:f5.sigma_30(ch[s],m) for s in pesi},{s:f5.tendenza_20(ch[s],m) for s in pesi},"s")
nuovi,cont=f5.tetto_per_moneta(nuovi,0.5,1.5); q={s:v*1.5 for s,v in nuovi.items()}
print("senza dati Gate:",len(senza),"| F5 base",sum(v>0 for v in pesi.values()),sum(v<0 for v in pesi.values()),"(paper 31 25) | F5TB",sum(v>0 for v in q.values()),sum(v<0 for v in q.values()),"(paper 9 8)")
print("F5 base x1.5 primi 10:",[(s[:-4],round(v*150,1)) for s,v in sorted(pesi.items(),key=lambda x:-abs(x[1]))[:10]])
manc=("ELSAUSDT","EVAAUSDT","FFUSDT","MMTUSDT")
def rit(s,a,b):
    d=gate(s,"5m",a,b)
    if a not in d or b not in d: return None
    return d[b][0]/d[a][0]-1
for nome,a,b in (("00:10-04:10",ep(2026,12,28,0,10),ep(2026,12,28,4,10)),("00:20-04:10",ep(2026,12,28,0,20),ep(2026,12,28,4,10))):
    tot=mm=0; buchi=[]; det={}
    for s,v in q.items():
        r=rit(s,a,b)
        if r is None: buchi.append(s); continue
        tot+=v*r
        if s in manc: mm+=v*r
        det[s]=(round(v*100,1),round(r*100,2),round(v*r*100,2))
    print(nome,"paper stimato",round(tot*100,2),"% | dalle 4 mancanti",round(mm*100,2),"| resto",round((tot-mm)*100,2),"| senza prezzo",buchi)
    for s in manc: print("   ",s,"(peso%, prezzo%, contributo)",det.get(s,"non in F5TB ricostruito"), "prezzo moneta %", None if rit(s,a,b) is None else round(rit(s,a,b)*100,2))
    print("    primi contributi:",sorted(det.items(),key=lambda x:-abs(x[1][2]))[:8])
# controllo: perche' le liste non coincidono
print("corti F5TB:",sorted((s[:-4],round(v*100,1)) for s,v in q.items() if v<0))
print("lunghi F5TB:",sorted((s[:-4],round(v*100,1)) for s,v in q.items() if v>0))
print("ELSA base",round(pesi.get("ELSAUSDT",0)*150,1),"tendenza",f5.tendenza_20(ch.get("ELSAUSDT",{}),m) if "ELSAUSDT" in ch else None,"nell'universo", sim.index("ELSAUSDT") in pos(m), "senza Gate:",senza)
# sensibilita': ELSA aggiunta ai corti (come nel paper vero) con la sua volatilita', stesso tetto
if "ELSAUSDT" in pesi:
    corti={s:1/f5.sigma_30(ch[s],m) for s,v in q.items() if v<0}; corti["ELSAUSDT"]=1/f5.sigma_30(ch["ELSAUSDT"],m)
    qq,_=f5.tetto_per_moneta({s:-v/sum(corti.values()) for s,v in corti.items()},0.5,1.5)
    a,b=ep(2026,12,28,0,10),ep(2026,12,28,4,10)
    print("con ELSA: 4 mancanti, contributo %", round(sum((qq[s]*1.5 if s in qq else q.get(s,0))*rit(s,a,b) for s in manc)*100,2), {s[:-4]:round(qq[s]*150,1) for s in qq})
