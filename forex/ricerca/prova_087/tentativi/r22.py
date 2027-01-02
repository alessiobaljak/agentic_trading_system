from lab import *
from r21 import GR,SG,Y,tabella,minimo,pz,T
from sklearn.linear_model import Ridge
# 1) quanto e' raro il caso Cina, guardando solo i bersagli larghi
Yb=Y[["dollaro","EUR","AUD"]]; gg=[c for c in SG.columns if c[0] not in("A","B")]; t=tabella(SG[gg],Yb); m,s=minimo(t); d=pd.DataFrame(m,index=[" ".join(c) for c in gg],columns=Yb.columns); print(d.stack().sort_values(ascending=False).head(6).round(2).to_dict())
rng=np.random.default_rng(1); mx=[]
for _ in range(400): mx.append(minimo(tabella(pd.DataFrame(np.roll(SG[gg].to_numpy(),rng.integers(260,len(SG)-260),axis=0),index=SG.index),Yb))[0].max())
print("massimo dei minimi su segnali spostati: media",np.mean(mx).round(2),"quota sopra 0.65:",np.mean(np.array(mx)>=.65).round(3))
# 2) regressione con freno, addestrata solo sul passato
rr=pd.concat([rb.loc["2003":"2015"],r.loc["2016":"2020"]])
def dati_(hh):
    o={}
    for g_,l in GR.items():
        s_=std(ZF[[c for c in l if c in ZF]].mean(axis=1))
        for nh,h in hh.items(): o[g_,nh]=b.noti(MH(s_,h).dropna(),rr.index).clip(-2,2)
    return pd.DataFrame(o).fillna(0)
X=dati_({"m":(21,42,63),"l":(90,126,250)}); X3=dati_({"u":(5,10,21,42,63,126)})
def cammina(X,y,al,target=10,primo=2010):
    yy=y.rolling(target).sum().shift(-target+1); p=pd.Series(0.0,index=X.index)
    for a in range(primo,2021):
        te=X.index.year==a; k=np.nonzero(te)[0][0]; tr=slice(0,k-target-3); mo=Ridge(alpha=al,fit_intercept=False).fit(X.iloc[tr],yy.iloc[tr].fillna(0)); p[te]=mo.predict(X[te])
    return p
Yt=pd.DataFrame({t_:sum(w*rr[c] for c,w in l) for t_,l in T.items()}); Yt=(Yt/Yt.rolling(120,min_periods=40).std().shift(2).bfill()).replace([np.inf,-np.inf],0).fillna(0)
for nome,XX in (("medio+lungo",X),("unica",X3)):
    for tg in ("EUR","dollaro","AUD","JPY","CAD","GBP","SEK"):
        for al in (3e2,3e3,3e4,3e5):
            p=cammina(XX,Yt[tg],al); q=p/p.rolling(500,min_periods=60).std().shift(1); x=(q.clip(-2,2)*Yt[tg]*.006).fillna(0)["2011":]; 
            if al in (3e3,3e5): print(f"{nome} {tg:8s} freno {al:8.0f} 11-15 {sh(x,'2011','2015'):5.2f} 16-20 {sh(x,'2016','2020'):5.2f} |"," ".join(f"{v:5.1f}" for v in anni(x)))
