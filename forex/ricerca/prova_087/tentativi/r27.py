from lab import *
from r25 import A20,B13,uk
from r26 import zA,zB
HH=(5,10,21,42,63,126)
OWN={"AUD":(["EWA"],uk("251851"),["EPP"]+uk("251874 253735")),"CAD":(["EWC"],uk("253721"),[]),"JPY":(["EWJ","SCJ"],uk("251866 251867 253742 253732"),[]),"MXN":(["EWW"],uk("253734"),[]),"ZAR":(["EZA"],uk("251877"),[]),"TRY":(["TUR"],uk("251879"),[]),"PLN":(["EPOL"],uk("251875"),[]),"SGD":(["EWS"],[],[]),"NZD":(["ENZL"],[],[]),"GBP":(["EWU","EWUS"],uk("253716 253739 251795 ") if "uk_251795" in ZF else uk("253716 253739"),[]),"CHF":(["EWL"],[],[]),"SEK":(["EWD"],[],[]),"NOK":(["ENOR"],[],[])}
rr=pd.concat([rb.loc["2003":"2015"],r.loc["2016":"2020"]])
def serie(z,y,hh=HH):
    k=b.noti(MH(z,hh).dropna(),rr.index).clip(-2,2).fillna(0); v=y.rolling(120,min_periods=40).std().shift(2).bfill(); return (k/v*y*.006).replace([np.inf,-np.inf],0).fillna(0)
if __name__=="__main__":
    d1,d2,d3={}, {}, {}
    for v,(a,e,m) in OWN.items():
        za=std(ZF[a].mean(axis=1)); zt=std(ZF[a+e+m].mean(axis=1)); d1[v]=serie(za,rr[v]); d2[v]=serie(zt,rr[v]); d3[v]=serie(std(za.fillna(0)-std(zA)),rr[v]-rr["EUR"]); riga(f"{v} USA",d1[v]); riga(f"{v} tutti",d2[v]); riga(f"{v} - Europa contro EUR",d3[v])
    ne=["AUD","CAD","JPY","MXN","ZAR","SGD","NZD","PLN","TRY"]; 
    for nome,l in (("fuori Europa G",["AUD","CAD","JPY","NZD"]),("fuori Europa tutte",ne),("tutte 13",list(OWN)),("AUD CAD MXN",["AUD","CAD","MXN"])):
        riga(f"{nome} USA",som({k:d1[k] for k in l})); riga(f"{nome} tutti",som({k:d2[k] for k in l})); riga(f"{nome} - Europa/EUR",som({k:d3[k] for k in l}))
