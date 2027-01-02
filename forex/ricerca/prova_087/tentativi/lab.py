import warnings; warnings.filterwarnings("ignore")
from lib import *
F,P=b.dollari_e_patrimonio(); r,_=R(); rb,pb=RB()
def zf(F_,P_,clip=4,n=500): x=F_/P_; return (x/x.rolling(n,min_periods=120).std()).clip(-clip,clip)
ZF=zf(F,P).replace([np.inf,-np.inf],np.nan)
def std(x): return x/x.rolling(500,min_periods=120).std()
def S(x,h): return x.rolling(h,min_periods=max(1,h//2)).sum()/h**.5/1.5
def MH(x,hh=(21,42,63,90,126)): return sum(S(x,h) for h in hh)/len(hh)*1.2
EU=["EZU","EWG","EWQ","EWI","EWP","EWN","EWO","EWK","FEZ","EUFN","IEV","EWU","EWL","EWD"]
A=std(ZF[EU].mean(axis=1)); USA=["uk_"+k for k in ("251900","253743","253740","253744","253745")]; B=-std(ZF[USA].mean(axis=1))
def rel(sig,lungo,corto=(),da="2003",tetto=2.0):
    o=[]
    for rr in (rb.loc[da:"2015"],r.loc["2016":"2020"]):
        k=b.noti(sig.dropna(),rr.index).clip(-tetto,tetto).fillna(0); y=rr[list(lungo)].mean(axis=1)-(rr[list(corto)].mean(axis=1) if len(corto) else 0); v=y.rolling(120,min_periods=40).std().shift(2).bfill(); o.append(k/v*y*.01)
    return pd.concat(o)
def riga(nome,x): print(f"{nome:36s} 03-15 {sh(x,'2003','2015'):5.2f} 16-20 {sh(x,'2016','2020'):5.2f} |"," ".join(f"{v:5.1f}" for v in anni(x)))
def som(d,pesi=None):
    d=pd.DataFrame(d).fillna(0); q=d/d.rolling(500,min_periods=60).std().shift(1).bfill().replace(0,np.nan); q=q.fillna(0)
    return (q*pd.Series(pesi if pesi is not None else 1.0,index=q.columns)).sum(axis=1)
