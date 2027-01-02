# il programma lineare con piu' liberta': ogni gruppo di fondi su ogni tipo di coppia, e gruppi in piu'; segni e pesi imparati solo dal passato
from r46 import *
from sklearn.linear_model import Ridge
import sys
H=(5,10,21,42,63,126); inv=1/Yp.rolling(120,min_periods=40).std().shift(2).bfill()
S1=lambda x,h: b.noti((x.rolling(h,min_periods=max(1,h//2)).sum()/(1.5*h**.5)).dropna(),rr.index).clip(-3,3).fillna(0)
uk_=lambda l:["uk_"+k for k in l.split()]
G={"A":zA,"B":zB2,"C":s.tipico(CINA),"casa":s.tipico(["IVV","IWM"]),"JPeu":s.tipico(uk_("251866 251867 253742 253732")),"mondo":s.tipico(uk_("251881 251882")),"EM":s.tipico(["EEM","IEMG","SPEM"]),"HK":s.tipico(["EWH"]),"AUS":s.tipico(["EWA"]),"CAN":s.tipico(["EWC"]),"JP":s.tipico(["EWJ","SCJ"]),"TLT":s.tipico(["TLT","IEF"]),"SHY":s.tipico(["SHY"]),"oro":s.tipico(["GLD","IAU"]),"HYG":s.tipico(["HYG"]),"EAFE":s.tipico(["EFA","IEFA","SCZ","ACWX"]),"EMB":s.tipico(["EMB","LEMB"]),"Asia":s.tipico(["EWT","EWY","THD","EIDO","EWM","INDA","EWS"]),"Lat":s.tipico(["EWZ","ILF","EWW"])}
SG_={(g,h):S1(z,h) for g,z in G.items() for h in H}
T1=["EURUSD","GBPUSD","SEK","NOK"]; T2=["EURAUD","EURCAD","EURJPY","EURNZD"]; T3=["AUDUSD","NZDUSD","CADUSD"]
def monta(gruppi,tipi,Yp=Yp):
    """gruppi = {tipo: [gruppi di fondi]}; una colonna per tipo, gruppo e finestra"""
    nomi=[(t,g,h) for t,l in gruppi.items() for g in l for h in H]; X={}
    for t,cp in tipi.items():
        for c in cp: X[c]=pd.DataFrame({k:(SG_[k[1],k[2]] if k[0]==t else 0.0) for k in nomi},index=rr.index)
    return pd.concat(X)
def corri(X,Y,al=1e5,n=21,primo=2011,ogni_anno=True):
    cp=list(dict.fromkeys(X.index.get_level_values(0))); T_=X.index.get_level_values(1); y=pd.concat({c:Y[c].rolling(n).sum().shift(-n+1)/n**.5 for c in cp}); p=pd.Series(0.0,index=X.index); Xn=X.to_numpy(); yn=y.to_numpy(); W={}
    for a in range(primo,2021):
        te=np.asarray(T_.year==a); lim=rr.index[rr.index.year==a][0]-pd.Timedelta(days=int(n*1.6)+5); tr=np.asarray(T_<lim)&~np.isnan(yn); m=Ridge(alpha=al,fit_intercept=False).fit(Xn[tr],yn[tr]); p[te]=m.predict(Xn[te]); W[a]=m.coef_
    return p.unstack(0)[cp],pd.DataFrame(W,index=X.columns)
def mostra(nome,P_,Y,primo=2011):
    s_=P_.stack(); x=(P_/s_[s_!=0].std()*Y[P_.columns]).sum(axis=1)[f"{primo}":]; print(f"{nome:46s} 11-15 {sh(x,'2011','2015'):5.2f} 16-20 {sh(x,'2016','2020'):5.2f} 11-20 {sh(x):5.2f} | min {anni(x).min():4.1f} |"," ".join(f"{v:4.1f}" for v in anni(x)),flush=True); return x
Y=(Yp*inv).clip(-5,5).fillna(0); TI={"t1":T1,"t2":T2,"t3":T3}
if __name__=="__main__":
    base_g={"t1":["A","B"],"t2":["A"],"t3":["C"]}
    for al in (3e4,1e5,3e5): mostra(f"A B | A | C, pesi per tipo, freno {al:.0e}",corri(monta(base_g,TI),Y,al)[0],Y)
    for al in (3e4,1e5,3e5): mostra(f"A B C ovunque, freno {al:.0e}",corri(monta({t:["A","B","C"] for t in TI},TI),Y,al)[0],Y)
    for al in (1e5,3e5): mostra(f"ABC + casa JPeu mondo, freno {al:.0e}",corri(monta({t:["A","B","C","casa","JPeu","mondo"] for t in TI},TI),Y,al)[0],Y)
    for al in (1e5,3e5,1e6): mostra(f"tutti i 19 gruppi ovunque, freno {al:.0e}",corri(monta({t:list(G) for t in TI},TI),Y,al)[0],Y)
    for al in (1e5,3e5,1e6): mostra(f"tutti tranne A B C, freno {al:.0e}",corri(monta({t:[x for x in G if x not in "ABC"] for t in TI},TI),Y,al)[0],Y)
    TU={"u1":T1+T3}; mostra("A B C, un peso solo per le 7 contro USD",corri(monta({"u1":["A","B","C"]},TU),Y)[0],Y); mostra("  piu' incroci con A",corri(monta({"u1":["A","B","C"],"t2":["A"]},{**TU,"t2":T2}),Y)[0],Y)
