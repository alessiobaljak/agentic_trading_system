"""Base comune del revisore: dati tagliati al 31/12/2024, motori scritti da zero, misure scritte da zero."""
import numpy as np, pandas as pd, math
from scipy.stats import norm
D='/home/user/agentic_trading_system/stock/ricerca/dati/'
R='/home/user/agentic_trading_system/stock/ricerca/'
Q='/tmp/claude-0/s/783908924507/scratchpad/rev4/'
FINE='2024-12-31'
def leggi(f,**k):
    x=pd.read_csv(f,index_col=0,parse_dates=True,**k); x=x[x.index<=FINE]; return x
S=leggi(D+'SPY.csv')
r=S['Adj Close'].pct_change()
fatt=S['Adj Close']/S['Close']
notte=S['Open']*fatt/S['Adj Close'].shift(1)-1; giorno=S['Adj Close']/(S['Open']*fatt)-1
_t=pd.read_csv(D+'p61_fred_DTB3.csv'); _t.columns=['d','t']; _t.index=pd.to_datetime(_t.d); _t=pd.to_numeric(_t.t,errors='coerce').dropna(); _t=_t[_t.index<=FINE]
def contanti(ix):
    return pd.Series([ _t[_t.index<d].iloc[-1]/100/252 if (_t.index<d).any() else 0. for d in ix],index=ix)
cal=S.index[S.index>='2016-01-04']
C=contanti(cal)
def dd(x):
    e=np.r_[1,np.cumprod(1+np.asarray(x))]; return float((e/np.maximum.accumulate(e)-1).min())
def nw(x,L=20):
    u=np.asarray(x)-np.mean(x); n=len(u); s=u@u/n
    for k in range(1,L+1): s+=2*(1-k/(L+1))*(u[k:]@u[:-k])/n
    return s
def mis(x,c=None,conf=None):
    x=x.dropna(); n=len(x); ann=(1+x).prod()**(252/n)-1; z=x-(c.reindex(x.index) if c is not None else 0)
    sh=z.mean()/z.std()*252**.5
    rapp=z.var(ddof=0)/nw(z); ne=n*rapp; t=sh*(ne/252)**.5; tt=sh*(min(ne,n)/252)**.5
    neg=z[z<0]; so=z.mean()*252/(np.sqrt((np.minimum(z,0)**2).mean())*252**.5)
    d=dict(n=n,annuo=ann,dd=dd(x),dd_oltre=dd(z),sh=sh,sortino=so,t=t,t_tetto=tt,neff=ne,
        anni={int(a):float((1+g).prod()-1) for a,g in x.groupby(x.index.year)},anni_oltre={int(a):float((1+g).prod()-1) for a,g in z.groupby(z.index.year)},
        sk=z.skew(),ku=z.kurt()+3)
    if conf is not None:
        s=conf.reindex(x.index); zs=s-(c.reindex(x.index) if c is not None else 0); d['sh_spy']=zs.mean()/zs.std()*252**.5; d['spy_annuo']=(1+s).prod()**(252/n)-1
        d['spy_dd']=dd(s); d['p_spy']=psr(d,d['sh_spy']); d['beta']=np.cov(z,zs)[0,1]/zs.var()
    return d
def psr(d,soglia=0.,n=None):
    n=n or d['neff']; a=d['sh']/252**.5; b=soglia/252**.5
    return float(norm.cdf((a-b)*math.sqrt(n-1)/math.sqrt(1-d['sk']*a+(d['ku']-1)/4*a*a)))
def soglia_max(V_sd,N):  # Bailey-Lopez de Prado: massimo atteso di N Sharpe annui con dispersione V_sd
    g=0.5772156649; return V_sd*((1-g)*norm.ppf(1-1/N)+g*norm.ppf(1-1/(N*math.e)))
SEC=0.0000206
def serie_chiusura(pos,lato,ix=None,fuori_contanti=False,rr=None):
    """pos[t] = peso tenuto dalla chiusura di t-1 alla chiusura di t; il cambio per il giorno t+1 si paga a t."""
    rr=r if rr is None else rr
    pos=pos.astype(float); lord=pos*rr.reindex(pos.index); dv=pos.shift(-1)-pos; dv=dv.fillna(0)
    x=lord-lato*dv.abs()-SEC*(-dv).clip(lower=0)
    if fuori_contanti: x=x+(1-pos)*C.reindex(pos.index)
    return x
# ---------------- 20
def feste(ix):
    att=pd.bdate_range(ix[0],ix[-1]); return att.difference(ix)
def finestre20(ix,a=-5,b=5,ev=None):
    if ev is None:
        ev=sorted({ix.searchsorted(h,side='right')-1 for h in feste(ix)})
    out=[];ult=-1;salt=[]
    for E in ev:
        e,x=E+a,E+b
        if e<0 or x>len(ix)-1: continue
        if e<ult: salt.append(E); continue
        out.append((e,x)); ult=x
    return out,salt
def pos20(ix,a=-5,b=5,ev=None,sh=0):
    f,_=finestre20(ix,a,b,ev); p=np.zeros(len(ix))
    for e,x in f:
        p[e+1+sh:min(x+sh,len(ix)-1)+1]=1
    return pd.Series(p,index=ix)
# ---------------- 50
v9=leggi(D+'p50_cboe_VIX9D.csv')['Close'].astype(float); vx=leggi(D+'p34_yahoo_VIX.csv')['Close'].astype(float)
def su(s,ix): return s.reindex(ix.union(s.index)).ffill(limit=5).reindex(ix)
ratio=su(v9,S.index)/su(vx,S.index)
def pos50(k=1.0,rit=2):
    sig=(~(ratio>k)).astype(float).where(ratio.notna()); return sig.shift(rit).loc[cal]
# ---------------- 56
epu=leggi(D+'p56_fred_USEPUINDXD.csv')['EPU'].astype(float)
def dec56():
    out=[]
    for f in pd.date_range('2016-01-04','2024-12-31',freq='W-FRI'):
        d=cal[cal.searchsorted(f,side='right')-1]
        if not out or d!=out[-1]: out.append(d)
    return out
def zz(e,c,W=156,m=5):
    e5=np.log(e.rolling(m).mean()); k=pd.DatetimeIndex([c-pd.Timedelta(days=7*i) for i in range(W)]); x=e5.reindex(k).to_numpy()
    return (x[0]-x.mean())/x.std(ddof=1) if np.isfinite(x).all() else np.nan
def dz(e,c,W=156,lag=28,m=5): return zz(e,c,W,m)-zz(e,c-pd.Timedelta(days=lag),W,m)
# ---------------- 96
vol=r.rolling(21).std()
def pos96(q=80,W=1000,m=21,conferma=True,rit=0,apertura=True):
    """peso tenuto DURANTE la seduta t (dall'apertura) ; restituisce anche il peso della notte prima"""
    v=(r.rolling(m).std()).to_numpy(); ix=S.index; per=ix.to_period('M'); cur=0.; p=np.zeros(len(ix)); ult=[i for i in range(len(ix)) if (i+1<len(ix) and per[i+1]!=per[i])]
    ult=[i for i in ult if ix[i]>=pd.Timestamp('2015-12-01')]; seg={}
    for i in ult:
        s=np.percentile(v[i-W:i],q); a,b=(v[i-1]>s),(v[i]>s)
        if (a==b) or not conferma: cur=0. if b else 1.
        seg[i]=cur
    cur=0.
    for t in range(len(ix)):
        if (t-1-rit) in seg: cur=seg[t-1-rit]
        p[t]=cur
    return pd.Series(p,index=ix).loc[cal],seg
def serie96(p,comm=0.0006,ap=True):
    pv=p.shift(1).fillna(0.); 
    x=pv*notte.loc[cal]+p*giorno.loc[cal]+(1-(p+pv)/2)*C-(p-pv).abs()*comm
    return x
