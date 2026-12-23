"""Revisione 155: codice del revisore, nessun import dalla prova. Dati della prova, solo fino al 31/12/2024."""
import numpy as np, pandas as pd
from pathlib import Path
R=Path("/home/user/agentic_trading_system/stock/ricerca"); D=R/"prova_155/dati"; FINE=pd.Timestamp("2024-12-31")
def leggi(f):
    d=pd.read_csv(f,index_col=0,parse_dates=True); d=d[d.index<=FINE]
    assert d.index.is_monotonic_increasing and not d.index.duplicated().any(); return d
Y={s:leggi(D/f"yahoo_{s}.csv") for s in ("SPY","SSO","VIX")}
PS={s:leggi(D/f"proshares_{s}.csv") for s in ("SSO","QLD","DDM","SDS","QID","DXD")}
CAL=Y["SPY"].index
P={s:Y[s]["Close"].reindex(CAL).to_numpy(float) for s in ("SPY","SSO")}
DV={s:Y[s]["Dividends"].reindex(CAL).fillna(0).to_numpy(float) for s in ("SPY","SSO")}
TR={s:np.r_[np.nan,(P[s][1:]+DV[s][1:])/P[s][:-1]-1] for s in P}
f=pd.read_csv(next(x for x in (R/"dati/fred_DTB3.csv",R/"dati/p61_fred_DTB3.csv") if x.exists())); f.columns=["d","t"]
f.index=pd.to_datetime(f.d); f=pd.to_numeric(f.t,errors="coerce"); f=f[f.index<=FINE].dropna()
CASH=(f.reindex(f.index.union(CAL)).ffill().shift(1).reindex(CAL)/100/252).fillna(0).to_numpy()
GG=np.r_[0,np.diff(CAL.values).astype("timedelta64[D]").astype(int)]
SEC=20.6e-6
ym=CAL.year*12+CAL.month
FM=np.array([i for i in range(len(CAL)) if i==len(CAL)-1 or ym[i+1]!=ym[i]])   # indice ultimo giorno del mese
SU,GIU=("SSO","QLD","DDM"),("SDS","QID","DXD")
def netto(giorno=-1,segni=None,quote=None):
    """giorno=-1: penultima seduta; 0: ultima; -2..."""
    segni=segni or {**{s:1 for s in SU},**{s:-1 for s in GIU}}
    pm=CAL[FM+giorno]; pm=pm[pm>="2006-09-01"]
    n=pd.Series(0.0,index=pm)
    for s,w in segni.items():
        q=(quote or {}).get(s,PS[s]["Shares Outstanding (000)"]).reindex(pm).to_numpy(float)
        n+=w*np.r_[np.nan,q[1:]/q[:-1]-1]
    n=n.iloc[1:]; assert n.notna().all(); return n
def zeta(n,minimo=36):
    v=n.to_numpy(); z=np.full(len(v),np.nan)
    for m in range(minimo,len(v)):
        X=np.c_[np.ones(m),v[:m]]; b=np.linalg.solve(X.T@X,X.T@v[1:m+1]); r=v[1:m+1]-X@b
        z[m]=r[-1]/np.sqrt(((r-r.mean())**2).sum()/(m-1))
    return pd.Series(z,index=n.index).dropna()
def quote_v1(z,su=0.5,giu=-0.5,basso=0.5,alto=1.5): return pd.Series(np.where(z>su,basso,np.where(z<giu,alto,1.0)),index=z.index)
def a_T0(e):
    """sposta dalla data del segnale all'ultima seduta dello stesso mese, come indice di riga"""
    m={CAL[i].to_period("M"):i for i in FM}; return {m[d.to_period("M")]:float(v) for d,v in e.items()}
def conto(ob,a,b,modo="SSO",cspy=2e-4,csso=5e-4,tasso=0.0675,reg=1,ritardo=0,div="reinv",rap=None,cap=None,sec=SEC,quote_intere=False):
    """ob {riga T0: quota}. modo SSO = SPY 2-e + SSO e-1; modo DEBITO = SPY e a prestito. Parte alla chiusura prima di a.
    reg = sedute fra scambio e regolamento per gli interessi. rap[(i,s)] = prezzo ordine/chiusura."""
    i0=CAL.searchsorted(pd.Timestamp(a))-1; i1=CAL.searchsorted(pd.Timestamp(b),side="right")-1
    ob={k+ritardo:v for k,v in ob.items()}; primo=ob[max(k for k in ob if k<=i0)]
    E=1.0 if cap is None else float(cap); q={"SPY":0.0,"SSO":0.0}; K=E; Kst={}; out=[]; Eprec=E
    for i in range(i0,i1+1):
        inter=costo=0.0; prima_K=Kst.get(i-1,0.0)
        if i>i0:
            deb=max(-Kst.get(i-1-reg,0.0),0.0); inter=deb*tasso/360*GG[i]
            K-=inter
            if prima_K>0: K+=prima_K*CASH[i]
            for s in q:
                if DV[s][i] and q[s]:
                    if div=="reinv": q[s]*=1+DV[s][i]/P[s][i]
                    else: K+=q[s]*DV[s][i]
        e=primo if i==i0 else ob.get(i)
        if e is not None:
            w=({"SPY":e,"SSO":0.0} if e<=1 else {"SPY":2-e,"SSO":e-1}) if modo=="SSO" else {"SPY":e,"SSO":0.0}
            px={s:P[s][i]*(rap or {}).get((i,s),1.0) for s in q}
            V=sum(q[s]*px[s] for s in q)+K; k=0.0; cc={"SPY":cspy,"SSO":csso}
            for _ in range(40):
                nq={s:w[s]*(V-k)/px[s] for s in q}
                if quote_intere: nq={s:np.floor(nq[s]+1e-9) for s in q}
                k=sum(abs(nq[s]-q[s])*px[s]*cc[s]+max(q[s]-nq[s],0)*px[s]*sec for s in q)
            costo=k; K=V-k-sum(nq[s]*px[s] for s in q); q=nq
            if abs(K)<1e-12*E: K=0.0
        Kst[i]=K; En=sum(q[s]*P[s][i] for s in q)+K
        out.append((En/Eprec-1,costo/Eprec,inter/Eprec,(q["SPY"]*P["SPY"][i]+2*q["SSO"]*P["SSO"][i])/En,(q["SPY"]*P["SPY"][i]+q["SSO"]*P["SSO"][i])/En,En)); Eprec=En
    d=pd.DataFrame(out,index=CAL[i0:i1+1],columns=["x","costo","int","espos","lordo","E"])
    d.iloc[1,0]=(1+d.iloc[0,0])*(1+d.iloc[1,0])-1; d.iloc[1,1]+=d.iloc[0,1]; d=d.iloc[1:].copy()
    d["spy"]=TR["SPY"][i0+1:i1+1]; d["c"]=CASH[i0+1:i1+1]; return d
ann=lambda x: float(np.prod(1+np.asarray(x))**(252/len(x))-1)
def dd(x):
    e=np.r_[1,np.cumprod(1+np.asarray(x))]; return float((e/np.maximum.accumulate(e)-1).min())
def sh(x): x=np.asarray(x); return float(x.mean()/x.std(ddof=1)*np.sqrt(252))
def t_nw(x,L=20,tetto=False):
    x=np.asarray(x,float); u=x-x.mean(); n=len(u); s=u@u/n; s0=s
    for k in range(1,L+1): s+=2*(1-k/(L+1))*(u[k:]@u[:-k])/n
    r=s0/s; r=min(r,1) if tetto else r
    return sh(x)*np.sqrt(round(n*r)/252)
P1,P2,P3=("2016-01-01","2024-12-31"),("2019-01-01","2024-12-31"),("2010-01-01","2015-12-31")
def mis(d):
    o=d.x-d.c; s=d.spy-d.c
    return dict(annuo=ann(d.x),spy=ann(d.spy),disc=dd(d.x),disc_spy=dd(d.spy),sh=sh(o),sh_spy=sh(s),t=t_nw(o),t_tetto=t_nw(o,tetto=True),costi=d.costo.sum()/len(d)*252)
# segnale col solo prezzo (V6)
pm_=CAL[FM-1]; pm_=pm_[pm_>="2006-09-01"]; cum_=np.cumprod(1+np.nan_to_num(TR["SPY"])); ix_=CAL.get_indexer(pm_)
R_MESE=pd.Series(cum_[ix_][1:]/cum_[ix_][:-1]-1,index=pm_[1:])
def z_prezzo(media=False):
    v=R_MESE.to_numpy(); return pd.Series([-(v[m]-(v[:m+1].mean() if media else 0))/v[:m+1].std(ddof=1) for m in range(36,len(v))],index=R_MESE.index[36:])
