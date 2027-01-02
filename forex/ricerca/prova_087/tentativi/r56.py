# ricetta che impara, variazioni: gruppi, finestre, coppie di addestramento, memoria, quante volte si rifa'
from r53 import *
rb5=rb.loc["2003":"2015"]; rr5=pd.concat([rb5,r.loc["2016":"2020"]])
def prepara(H=H,dal="2006",gruppi={"A":"EUR-USD EUR-X","B":"EUR-USD","C":"X-USD"},extra_addestra=(),G=G):
    R5=rr5[dal:]; S5={(g,h):b.noti((G[g].rolling(h,min_periods=max(1,h//2)).sum()/(1.5*h**.5)).dropna(),R5.index).clip(-3,3).fillna(0).to_numpy() for g in gruppi for h in H}
    cp={"EURUSD":("EUR",None,"EUR-USD"),"GBPUSD":("GBP",None,"EUR-USD"),"SEK":("SEK",None,"EUR-USD"),"NOK":("NOK",None,"EUR-USD"),"EURAUD":("EUR","AUD","EUR-X"),"EURCAD":("EUR","CAD","EUR-X"),"EURJPY":("EUR","JPY","EUR-X"),"EURNZD":("EUR","NZD","EUR-X"),"AUDUSD":("AUD",None,"X-USD"),"NZDUSD":("NZD",None,"X-USD"),"CADUSD":("CAD",None,"X-USD")}
    for e in extra_addestra: cp[e]={"PLN":("PLN",None,"EUR-USD"),"CZK":("CZK",None,"EUR-USD"),"HUF":("HUF",None,"EUR-USD"),"CHF":("CHF",None,"EUR-USD"),"SGD":("SGD",None,"X-USD"),"ZAR":("ZAR",None,"X-USD"),"MXN":("MXN",None,"X-USD"),"EURCHF":("EUR","CHF","EUR-X")}[e]
    X,Yd={},{}
    for c,(a,z,t) in cp.items():
        y=R5[a]-(R5[z] if z else 0); Yd[c]=(y/y.rolling(120,min_periods=40).std().shift(2).bfill()).replace([np.inf,-np.inf],0).clip(-5,5).fillna(0); X[c]=np.column_stack([S5[g,h]*(1.0 if t in gruppi[g].split() else 0.0) for g in gruppi for h in H])
    return R5.index,X,pd.DataFrame(Yd),list(cp)[:11]
def gira(nome,al=1e5,n=21,memoria=None,mesi=12,scambia=None,**k):
    ix,X,Y,prime=prepara(**k); Yn={c:(Y[c].rolling(n).sum().shift(-n+1)/n**.5).to_numpy() for c in X}; P=pd.DataFrame(0.0,index=ix,columns=prime+[e for e in (scambia or []) if e not in prime])
    for a in pd.date_range("2011-01-01","2020-12-31",freq=f"{mesi}MS"):
        fine=a+pd.DateOffset(months=mesi); tr=np.asarray(ix<a-pd.Timedelta(days=int(n*1.6)+5)); tr&=np.asarray(ix>=a-pd.Timedelta(days=365*memoria)) if memoria else True; te=np.asarray((ix>=a)&(ix<fine))
        A=np.vstack([X[c][tr] for c in X]); B_=np.concatenate([Yn[c][tr] for c in X]); ok=~np.isnan(B_); A,B_=A[ok],B_[ok]; w=np.linalg.solve(A.T@A+al*np.eye(A.shape[1]),A.T@B_); sc=(A@w).std()
        for c in P: P.loc[te,c]=X[c][te]@w/sc
    x=(P.clip(-2.5,2.5)*Y[P.columns]).sum(axis=1)["2011":]; z=x.copy(); z[(z.index>="2020-02-20")&(z.index<="2020-04-10")]=0; print(f"{nome:44s} 11-15 {sh(x,'2011','2015'):5.2f} 16-20 {sh(x,'2016','2020'):5.2f} (senza marzo 2020 {sh(z,'2016','2020'):4.2f}) | min {anni(x).min():4.1f} |"," ".join(f"{v:4.1f}" for v in anni(x)),flush=True); return x
if __name__=="__main__":
    gira("ricetta 1"); gira("dal 2003",dal="2003"); gira("dal 2008",dal="2008"); gira("rifatta ogni 3 mesi",mesi=3); gira("rifatta ogni mese",mesi=1)
    for m in (5,8): gira(f"memoria {m}",memoria=m)
    gira("finestre 3-250",H=(3,5,10,21,42,63,126,250)); gira("finestre 5 21 63 126",H=(5,21,63,126)); gira("finestre 10 42",H=(10,42))
    gira("addestrata anche su altre 7",extra_addestra=("PLN","CZK","HUF","CHF","SGD","ZAR","MXN")); gira("altre 4 anche scambiate",extra_addestra=("PLN","CZK","HUF","SGD"),scambia=["PLN","CZK","HUF","SGD"])
    tu="EUR-USD EUR-X X-USD"
    gira("Cina su tutte contro USD",gruppi={"A":"EUR-USD EUR-X","B":"EUR-USD","C":"EUR-USD X-USD"}); gira("America anche su X",gruppi={"A":"EUR-USD EUR-X","B":"EUR-USD X-USD","C":"X-USD"}); gira("tutto ovunque",gruppi={"A":tu,"B":tu,"C":tu})
    base_={"A":"EUR-USD EUR-X","B":"EUR-USD","C":"X-USD"}
    for g in ("casa","JPeu","mondo","EM","HK","AUS","CAN","JP","TLT","SHY","oro","HYG","EAFE","EMB","Asia","Lat"): gira(f"piu' {g} su X-USD",gruppi={**base_,g:"X-USD"}); gira(f"piu' {g} su EUR-USD",gruppi={**base_,g:"EUR-USD"})
    gira("piu' casa JPeu mondo su X",gruppi={**base_,"casa":"X-USD","JPeu":"X-USD","mondo":"X-USD"})
