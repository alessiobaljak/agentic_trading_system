# programmi che imparano, solo sui flussi delle tre gambe, addestrati solo sul passato e su tutte le coppie insieme
from r46 import *
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
H=(5,10,21,42,63,126); inv=1/Yp.rolling(120,min_periods=40).std().shift(2).bfill(); Y=(Yp*inv).clip(-5,5).fillna(0)
S1=lambda x,h: b.noti((x.rolling(h,min_periods=max(1,h//2)).sum()/(1.5*h**.5)).dropna(),rr.index).clip(-3,3).fillna(0)
zc=s.tipico(CINA); fe={}
for c in Yp.columns:
    own={"EURAUD":"AUD","EURCAD":"CAD","EURJPY":"JPY","EURNZD":"NZD"}.get(c); k={}
    for h in H:
        eu=c in("EURUSD","GBPUSD","SEK","NOK") or own; k[f"A{h}"]=S1(zA,h)*(1 if eu else 0); k[f"B{h}"]=S1(zB2,h)*(1 if eu and not own else 0); k[f"P{h}"]=S1(PR[own].fillna(0),h) if own else zA.reindex(rr.index).fillna(0)*0; k[f"C{h}"]=S1(zc,h)*(0 if eu else 1)
    for h in (21,63,250): k[f"m{h}"]=Y[c].rolling(h).sum().shift(1).fillna(0)/h**.5
    fe[c]=pd.DataFrame(k)
X=pd.concat(fe); cols=list(X.columns); T_=X.index.get_level_values(1)
def target(n): return pd.concat({c:Y[c].rolling(n).sum().shift(-n+1)/n**.5 for c in Yp.columns})
def prova(nome,mod,n,cc,primo=2011):
    y=target(n); p=pd.Series(0.0,index=X.index)
    for a in range(primo,2021):
        te=T_.year==a; lim=rr.index[rr.index.year==a][0]-pd.Timedelta(days=int(n*1.6)+5); tr=(T_<lim)&y.notna().to_numpy(); m=mod().fit(X.loc[tr,cc],y[tr]); p[te]=m.predict(X.loc[te,cc])
    P_=p.unstack(0)[list(Yp.columns)]; P_=P_/P_.stack().std(); x=(P_*Y).sum(axis=1)*.001; x=x[f"{primo}":]; print(f"{nome:42s} 11-15 {sh(x,'2011','2015'):5.2f} 16-20 {sh(x,'2016','2020'):5.2f} |"," ".join(f"{v:4.1f}" for v in anni(x)),flush=True)
fl_=[c for c in cols if c[0] in "ABPC"]
if __name__=="__main__":
  for n in (5,21):
    for al in (1e3,1e5): prova(f"lineare, freno {al:.0e}, {n} giorni, flussi",lambda: Ridge(alpha=al,fit_intercept=False),n,fl_)
    prova(f"lineare, flussi e prezzi, {n} giorni",lambda: Ridge(alpha=1e4,fit_intercept=False),n,cols)
    prova(f"alberi, flussi, {n} giorni",lambda: HistGradientBoostingRegressor(max_iter=60,learning_rate=.03,max_leaf_nodes=6,min_samples_leaf=800,l2_regularization=50),n,fl_)
    prova(f"alberi, flussi e prezzi, {n} giorni",lambda: HistGradientBoostingRegressor(max_iter=60,learning_rate=.03,max_leaf_nodes=6,min_samples_leaf=800,l2_regularization=50),n,cols)
