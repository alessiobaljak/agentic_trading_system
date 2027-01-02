# costruzione del portafoglio: stesse previsioni, pesi che tengono conto dei legami fra le coppie
from r29 import *
rr=pd.concat([rb.loc["2006":"2015"],r.loc["2016":"2020"]]); CINA=["FXI","MCHI","GXC"]
zB2=s.tipico(s.AMERICA).fillna(0); N=lambda x: b.noti(x.dropna(),rr.index).clip(-2,2).fillna(0)
at=N(s.somma(s._scala(zA-zB2))); cr={v:N(s.somma(s._scala(zA-PR[v].fillna(0)))) for v in ("AUD","CAD","JPY","NZD")}; ci=-N(s.somma(s.tipico(CINA)))
Yp=pd.DataFrame({"EURUSD":rr.EUR,"GBPUSD":rr.GBP,"SEK":rr.SEK,"NOK":rr.NOK,**{f"EUR{v}":rr.EUR-rr[v] for v in cr},**{f"{v}USD":rr[v] for v in ("AUD","NZD","CAD")}})
def conto_(zp,lam,n=250,cov=True):
    """zp: segnale per coppia (attese = segnale * oscillazione); pesi = (covarianza con freno)^-1 attese"""
    X=Yp.to_numpy(); Z=zp.to_numpy(); w=np.zeros_like(X); 
    for t in range(n+2,len(X)):
        if t%5==0 or t==n+2: S_=np.cov(X[t-n-1:t-1].T); sd=np.sqrt(np.diag(S_)); C=S_/np.outer(sd,sd); I=np.linalg.inv((1-lam)*C+lam*np.eye(len(sd)))
        w[t]=(I@Z[t])/sd*.01
    return pd.Series((w*X).sum(1),index=Yp.index),pd.DataFrame(w,index=Yp.index,columns=Yp.columns)
def seg(a=1.0,bl=.4,i=.6,c=.3): return pd.DataFrame({"EURUSD":a*at,"GBPUSD":bl*at,"SEK":bl*at,"NOK":bl*at,**{f"EUR{v}":i*cr[v] for v in cr},**{f"{v}USD":c*ci for v in ("AUD","NZD","CAD")}})
if __name__=="__main__":
    for nome,z in (("ricetta 1",seg(1,.4,.52,.30)),("ricetta 2",seg(1,.4,.52,0)),("tutte uguali",seg(1,1,1,.5)),("senza Cina uguali",seg(1,1,1,0)),("euro solo",seg(1,0,1,0))):
        for lam in (1.0,.7,.5,.3,.1): x,w=conto_(z,lam); riga2(f"{nome} freno {lam}",x)
