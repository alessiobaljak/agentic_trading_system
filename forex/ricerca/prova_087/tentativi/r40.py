# la stessa ricerca delle tre gambe su segnali spostati nel tempo (rotazione, legami fra fondi intatti)
from r29 import *
from r21 import GR
rr2=pd.concat([rb.loc["2007":"2015"],r.loc["2016":"2020"]]); ix=rr2["2008":].index
HHS={"5-126":(5,10,21,42,63,126),"5-21":(5,10,21),"21-63":(21,42,63),"42-126":(42,63,126),"3-250":(3,5,10,21,42,63,126,250)}
vn=lambda y:(y/y.rolling(120,min_periods=40).std().shift(2).bfill()).fillna(0)["2008":].to_numpy()*.01
YT=vn(rr2["EUR"]); YR=np.column_stack([vn(rr2[v]-rr2["EUR"]) for v in ("AUD","CAD","JPY","NZD")]); YC=sum(vn(rr2[v]) for v in ("AUD","NZD","CAD"))/3**.5; YF=sum(vn(rr2[v]) for v in G9)/9**.5; YE=vn(rr2["EUR"])
N=lambda sig:b.noti(sig.dropna(),rr2.index).clip(-2,2).fillna(0)["2008":].to_numpy()
ST=np.column_stack([N(s.somma(s._scala(a),hh)) for a in (zA,-zB,zA-zB) for hh in HHS.values()]); SR_=[np.column_stack([N(s.somma(s._scala(PR[v].fillna(0)-zA),hh)) for v in ("AUD","CAD","JPY","NZD")]) for hh in HHS.values()]
nomi=[g for g in GR if g not in ("A","B")]; SC=np.column_stack([N(s.somma(s.tipico([x for x in GR[g] if x in ZF]),hh)) for g in nomi for hh in (HHS["5-126"],HHS["5-21"],HHS["42-126"])])
an=ix.year.to_numpy(); i2=an>=2016; A_=np.column_stack([an==a for a in range(2008,2021)])
sh_=lambda x: x.mean(0)/x.std(0)*260**.5
def cerca(k):
    ro=lambda M: np.roll(M,k,axis=0)
    def meglio(X): q=sh_(X); j=np.nanargmax(np.abs(q)); x=X[:,j]*np.sign(q[j]); return x/x.std(),j
    t,jt=meglio(ro(ST)*YT[:,None]); q,jr=meglio(np.column_stack([(ro(M)*YR).sum(1) for M in SR_])); S_=ro(SC); c,jc=meglio(np.column_stack([S_*y[:,None] for y in (YC,YF)]))
    x=1.3*t+q+.5*c; y=x*A_.T; return sh_(t),sh_(q),sh_(c),sh_(x),sh_(x[i2]),int((np.array([x[A_[:,j]].sum() for j in range(13)])>0).sum()),(jt,jr,jc)
if __name__=="__main__":
    v=cerca(0); print("vero: T %.2f R %.2f C %.2f insieme 08-20 %.2f, 16-20 %.2f, anni in guadagno su 13: %d"%v[:6],v[6],"gruppo C:",nomi[v[6][2]%SC.shape[1]//3])
    rng=np.random.default_rng(87); Q=np.array([cerca(int(k))[:6] for k in rng.integers(250,len(ix)-250,1000)])
    for j,n in enumerate(("T","R","C","insieme 08-20","insieme 16-20","anni in guadagno su 13")): print(f"mescolati {n}: media {Q[:,j].mean():.2f}, 95 su 100 sotto {np.percentile(Q[:,j],95):.2f}, 99 su 100 sotto {np.percentile(Q[:,j],99):.2f}, quota sopra il vero {(Q[:,j]>=v[j]).mean():.3f}")
