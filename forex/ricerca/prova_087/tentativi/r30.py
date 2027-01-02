from r29 import *
from r24 import REL,loc,us
T,Rr=ramo_T(),ramo_R(); base_=T+Rr
def zz(x): return x/x.rolling(500,min_periods=120).std()
cand={}
for h in (21,63,126,250):
    e=zz(REL["EUR"].rolling(h).sum()); cand[f"borsa Eu-Usa {h} EURUSD"]=gamba(e,rr["EUR"]); cand[f"borsa x-Eu {h} incroci"]=sum(gamba(zz((loc[v]-loc["EUR"]).rolling(h).sum()),rr[v]-rr["EUR"]) for v in ("AUD","CAD","JPY"))/3**.5
    cand[f"borsa {h} AUD CAD JPY/USD"]=sum(gamba(zz(REL[v].rolling(h).sum()),rr[v]) for v in ("AUD","CAD","JPY","GBP","CHF","SEK"))/6**.5
fx=pb.reindex(nav_i:=REL.index,method="ffill")
for h in (21,63,126,250): cand[f"prezzo EUR {h}"]=gamba(zz(np.log(fx["EUR"]).diff(h)).shift(1),rr["EUR"])
# flussi verso oro, titoli, Cina, casa: su euro-dollaro
for n,l,sg in (("Cina",["FXI","MCHI","GXC"],-1),("IVV",["IVV","IWM"],-1),("TLT",["TLT","IEF"],1),("SHY",["SHY"],1),("EM",["EEM","IEMG","SPEM"],-1),("EMB",["EMB","LEMB"],1),("IGOV",["IGOV","BWX","ISHG"],1),("oro",["GLD","IAU"],1),("HEFA-EFA",None,1)):
    z=s.tipico(l) if l else s._scala(s.tipico(["HEFA","HAWX","HSCZ"]).fillna(0)-s.tipico(["EFA","IEFA","SCZ","ACWX"]).fillna(0))
    cand[f"{n} -> EURUSD"]=gamba(s.somma(sg*z),rr["EUR"]); cand[f"{n} -> AUD CAD MXN/USD"]=sum(gamba(s.somma(sg*z),rr[v]) for v in ("AUD","CAD"))/2**.5
    cand[f"{n} -> JPY CHF"]=sum(gamba(s.somma(sg*z),rr[v]) for v in ("JPY","CHF"))/2**.5
for v in ("SEK","GBP","CHF","NOK","PLN","CZK","HUF"): cand[f"T su {v}"]=gamba(s.somma(s._scala(zA-zB)),rr[v])
b0=base_["2008":]; 
for n,x in cand.items():
    x=x["2008":]; c=x.corr(b0); k=b0/b0.std()+.5*x/x.std(); print(f"{n:30s} 08-15 {sh(x,'2008','2015'):5.2f} 16-20 {sh(x,'2016','2020'):5.2f} legame {c:5.2f} | insieme (meta' peso) 08-15 {sh(k,'2008','2015'):5.2f} 16-20 {sh(k,'2016','2020'):5.2f} min anno {anni(k).min():4.1f}")
