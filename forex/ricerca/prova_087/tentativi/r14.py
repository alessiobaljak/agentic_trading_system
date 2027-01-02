from lib import *
from r8 import *
from r10 import me,m10,S,ZF,EU
from r13 import rel
from r2 import coppia
MH=lambda x,hh=(21,42,63,90,126): sum(S(x,h) for h in hh)/len(hh)*1.2
def std(x): return x/x.rolling(500,min_periods=120).std()
if __name__=="__main__":
    print("fondo proprio, media di finestre 21-126"); 
    for v,l in {"AUD":["EWA"],"AUD2":["EWA","EPP"],"CAD":["EWC"],"JPY":["EWJ","SCJ"],"JPYs":["SCJ"],"GBP":["EWU"],"CHF":["EWL"],"SEK":["EWD"],"MXN":["EWW"],"ZAR":["EZA"],"PLN":["EPOL"],"TRY":["TUR"],"SGD":["EWS"],"NZD":["ENZL"]}.items(): rel(f"{v} {l}",MH(std(ZF[l].mean(axis=1))),[v[:3]],[])
    print("senza il fattore Europa (residuo)");
    for v,l in {"AUD":["EWA"],"CAD":["EWC"],"JPY":["EWJ","SCJ"],"GBP":["EWU"],"CHF":["EWL"],"SEK":["EWD"],"MXN":["EWW"],"SGD":["EWS"],"ZAR":["EZA"]}.items():
        y=std(ZF[l].mean(axis=1)); be=(y*me).rolling(750,min_periods=250).mean()/(me**2).rolling(750,min_periods=250).mean(); rel(f"{v} residuo contro USD",MH(y-be*me),[v],[]); rel(f"{v} - Europa contro EUR",MH(y-me),[v],["EUR"])
    usa=["uk_"+k for k in ("251900","253743","253740","253744","253745","251881","251882")]; 
    a=std(ZF[usa[:5]].mean(axis=1)); rel("europei comprano USA -> -EUR",-MH(a),["EUR"],[]); rel("idem -> -GBP",-MH(a),["GBP"],[]); rel("idem solo borsa",-MH(std(ZF[usa[:3]].mean(axis=1))),["EUR"],[]); rel("idem solo titoli",-MH(std(ZF[usa[3:5]].mean(axis=1))),["EUR"],[]); rel("idem mondo",-MH(std(ZF[usa[5:]].mean(axis=1))),["EUR"],[])
    for h in (1,5,21,63,126): rel(f"europei USA {h}",-S(a,h),["EUR"],[])
    tl=std(ZF[["TLT","IEF","SHY"]].mean(axis=1))
    for h in (1,2,3,5,10): rel(f"Treasury USA -> tutte {h}",S(tl,h),G9,[])
