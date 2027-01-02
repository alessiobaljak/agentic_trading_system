# giorni con flussi enormi: che cosa fa la valuta nei giorni dopo (rendimenti divisi per l'oscillazione, per cento)
from r31 import *
import itertools
rr=pd.concat([rb.loc["2007":"2015"],r.loc["2016":"2020"]]); vo=lambda y:y/y.rolling(120,min_periods=40).std().shift(2).bfill()
G_={"Europa":s.EUROPA,"America eu":s.AMERICA,"Cina":["FXI","MCHI","GXC"],"Giappone":["EWJ","SCJ"],"Giappone eu":["uk_251866","uk_251867","uk_253742","uk_253732"],"Australia":["EWA"],"Canada":["EWC"],"Messico":["EWW"],"UK":["EWU"],"Svizzera":["EWL"],"Svezia":["EWD"],"Turchia":["TUR"],"Sudafrica":["EZA"],"Polonia":["EPOL"],"casa":["IVV","IWM"],"TLT":["TLT"],"SHY":["SHY"],"oro":["GLD","IAU"],"EMB":["EMB"],"HYG":["HYG"],"EM":["EEM","IEMG"],"EAFE":["EFA","IEFA"],"Brasile":["EWZ"],"copertiGiapp":["HEWJ"],"copertiEuropa":["HEZU"],"copertiEAFE":["HEFA"],"corti yen":["YCS"],"corti euro":["EUO"]}
B_={"EUR":rr.EUR,"GBP":rr.GBP,"JPY":rr.JPY,"AUD":rr.AUD,"CAD":rr.CAD,"CHF":rr.CHF,"SEK":rr.SEK,"MXN":rr.MXN,"ZAR":rr.ZAR,"TRY":rr["TRY"],"PLN":rr.PLN,"dollaro":rr[G9].mean(axis=1),"AUDJPY":rr.AUD-rr.JPY,"EURJPY":rr.EUR-rr.JPY}
Yb={k:vo(v).clip(-6,6).fillna(0) for k,v in B_.items()}
def misura(z,y,soglia,tieni,segno=0):
    k=b.noti(z.dropna(),rr.index); nuovo=pd.Series(np.r_[True,np.diff(z.dropna().index.get_indexer(z.dropna().index))>0],index=z.dropna().index); ev=np.sign(k).where(k.abs()>=soglia,0).fillna(0)
    # un evento conta solo il primo giorno in cui si conosce
    kk=b.noti(pd.Series(np.arange(len(z.dropna())),index=z.dropna().index),rr.index); ev=ev.where(kk!=kk.shift(1),0); pos=ev.rolling(tieni,min_periods=1).sum().clip(-1,1); x=pos*y; return x,int((ev!=0).sum())
ris=[]
for (g,l),(v,y),so,ti in itertools.product(G_.items(),Yb.items(),(2.0,3.0),(1,3,5,10)):
    x,n=misura(s.tipico(l),y,so,ti); p=[sh(x,a,e) for a,e in (("2008","2012"),("2013","2015"),("2016","2018"),("2019","2020"),("2008","2020"))]; ris.append((g,v,so,ti,n,*p))
d=pd.DataFrame(ris,columns="gruppo valuta soglia giorni eventi 08-12 13-15 16-18 19-20 08-20".split()); q=d[["08-12","13-15","16-18","19-20"]]; d["minimo"]=np.where(np.sign(q).abs().sum(axis=1)==4,np.where((np.sign(q).sum(axis=1).abs()==4),q.abs().min(axis=1),0),0)
print(len(d),"casi; stesso segno nei quattro pezzi:",(d.minimo>0).mean().round(3),"(a caso 0,125)"); print(d.sort_values("minimo",ascending=False).head(22).round(2).to_string()); print(d.reindex(d["08-20"].abs().sort_values(ascending=False).index).head(14).round(2).to_string())
d.to_csv("/home/user/agentic_trading_system/forex/ricerca/dati/p087/mio/r61.csv")
