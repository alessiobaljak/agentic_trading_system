"""Il mio conto dello stop a -35%: scritto da capo. Dagli ingredienti (pesi, prezzi orari relativi, funding, spese) al capitale. Nessuna funzione del motore del repository.
Regola: valore = capitale_inizio * (1 + somma peso*(prezzo/prezzo_apertura - 1) - spese). Massimo = piu' alto valore visto dalla (ri)partenza. Stop se valore <= 65% del massimo o del capitale di partenza della fase.
Allo stop si vende tutto pagando il costo per moneta; si ricompra al primo lunedi' almeno 3 giorni dopo."""
import pickle,sys,math,datetime as dt
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
MARK=Path("/home/user/agentic_trading_system/research/programma7/risultati_duecentottantaduesima/mark_1m")
giorno=lambda g:(dt.date(1970,1,1)+dt.timedelta(days=int(g)))
ULT=20800
class Minuti:
    def __init__(s): s.c={}; s.manca=0
    def get(s,sim,g):
        k=(sim,g)
        if k not in s.c:
            b=sim.split("_prima_del_")[0]; r=None
            for suf in("",".mese"):
                f=MARK/f"{b}-1m-{giorno(g).isoformat()}{suf}.npz"
                if f.exists():
                    z=np.load(f); r=z["c"]/float(z["o0"]); break
            s.c[k]=r
        return s.c[k]
MIN=Minuti()
def corri(P,stop=True,minuti=False,passo=1,soglia=.65,alza=1.0):
    H=P["H"]; nd=H//24; day0=np.asarray(P["day0"]); n=P["n"]; costo=np.asarray(P["costo"])
    cap=1.; mx=1.; fase=1.; salta=-1; riparto=False
    G=[];EV=[];VH=[]; letti=saltati=0
    for k in range(n):
        if k<salta:
            G+=[(int(day0[k])+d,cap) for d in range(nd)]; VH.append(np.full(H,cap)); continue
        sp=P["sp_n"][k]
        if k==salta: mx=fase=cap; sp=P["ap"][k]
        nz=np.asarray(P["nz"][k]); C=P["C"][k]; w=np.asarray(P["w"][k]); f=float(P["fund"][k])
        v=cap*(1+(C-1)@w-sp)                # valore a ogni ora
        colpo=None
        if stop:
            for d in range(nd):
                a,b=d*24,(d+1)*24
                fatto=False
                if minuti:
                    lo=np.where(w>0,P["Lo"][k][a:b],P["Hi"][k][a:b]); hi=np.where(w>0,P["Hi"][k][a:b],P["Lo"][k][a:b])
                    vmin=cap*(1+(lo-1)@w-sp).min(); vmax=max(mx,cap*(1+(hi-1)@w-sp).max())
                    if vmin<=1.03*soglia*max(vmax,fase):
                        base=C[a-1] if d else np.ones(len(nz)); X=np.empty((1440,len(nz))); perso=0.
                        for q,j in enumerate(nz):
                            r=MIN.get(P["simboli"][j],int(day0[k])+d)
                            if r is None: perso+=abs(w[q]); X[:,q]=np.repeat(C[a:b,q],60)
                            else: X[:,q]=base[q]*r
                        if perso<=.05*np.abs(w).sum():
                            fatto=True; letti+=1
                            vm=cap*(1+(X-1)@w-sp); idx=np.arange(passo-1,1440,passo); vs=vm[idx]
                            run=np.maximum.accumulate(np.maximum(mx*alza,vs)); hit=np.flatnonzero(vs<=soglia*np.maximum(run,fase))
                            if len(hit):
                                m=idx[hit[0]]; colpo=(d,m/60,float(vm[m]/cap+sp-1),X[m]); break
                            mx=max(mx,float(vs.max()))
                        else: saltati+=1
                if not fatto:
                    vv=v[a:b]; run=np.maximum.accumulate(np.maximum(mx,vv)); hit=np.flatnonzero(vv<=soglia*np.maximum(run,fase))
                    if len(hit): h=int(hit[0]); colpo=(d,h+1.,None,C[a+h]); break
                    mx=max(mx,float(vv.max()))
        else: mx=max(mx,float(v.max()))
        if colpo is None:
            for d in range(nd-1): G.append((int(day0[k])+d,v[d*24+23]-cap*f*(d+1)*24/H))
            cap=cap*(1+P["lordo"][k]-sp-f); mx=max(mx,cap); G.append((int(day0[k])+nd-1,cap)); VH.append(v)
            continue
        d,ore,_,X=colpo
        for q in range(d): G.append((int(day0[k])+q,v[q*24+23]-cap*f*(q+1)*24/H))
        lordo=float((X-1)@w)-sp; fuori=float((np.abs(w)*X*costo[nz]).sum())
        val=cap*(1+lordo); cap=cap*(1+lordo-f*(d*24+ore)/H-fuori)
        G+=[(int(day0[k])+q,cap) for q in range(d,nd)]
        vv=v.copy(); vv[d*24+int(math.ceil(ore))-1]=val; vv[d*24+int(math.ceil(ore)):]=cap; VH.append(vv)
        g=int(day0[k])+d; r=g+3
        while (r+3)%7: r+=1                 # 1 gennaio 1970 = giovedi': lunedi' quando (giorno+3)%7==0
        salta=int(np.searchsorted(day0,r)); EV.append((giorno(g).isoformat(),round(ore,2)))
    return G,EV,np.concatenate(VH),(letti,saltati)
def misura(G,VH):
    G=[(g,c) for g,c in G if g<=ULT]; M={};A={};p=1.
    for g,c in G:
        x=giorno(g); M[(x.year,x.month)]=c; A[x.year]=c
    def g_in(D_):
        p=1.;o={}
        for k_,c in D_.items(): o[k_]=c/p-1; p=c
        return o
    m,a=g_in(M),g_in(A); V=np.concatenate([[1.],VH[:len(G)*24]]); dd=(V/np.maximum.accumulate(V)-1).min()
    return dict(x=G[-1][1],mesi=f"{sum(v>0 for v in m.values())}/{len(m)}",anni=f"{sum(v>0 for v in a.values())}/{len(a)}",dd=round(100*dd,1),per_anno={k:round(100*v) for k,v in a.items()},m=m)
if __name__=="__main__":
    P={}
    for f in("f5.pkl","g1.pkl"):
        if (D/f).exists(): P.update(pickle.load(open(D/f,"rb")))
    R={}
    for n in("F5","F5T","G1","F5T50"):
        for L in(1.5,1.,.75):
            if (n,L) not in P: continue
            for modo in("senza","ora","minuto"):
                if modo=="minuto" and n=="G1": continue
                G,EV,VH,cn=corri(P[(n,L)],stop=modo!="senza",minuti=modo=="minuto")
                z=misura(G,VH); R[(n,L,modo)]=(G,EV,VH)
                print(f"{n} {int(200*L)}% {modo:7s} da 1.000: {1000*z['x']:>12,.0f} mesi {z['mesi']} anni {z['anni']} caduta {z['dd']}% stop {EV} {z['per_anno']} {cn if modo=='minuto' else ''}",flush=True)
    pickle.dump(R,open(D/"mio.pkl","wb"))
