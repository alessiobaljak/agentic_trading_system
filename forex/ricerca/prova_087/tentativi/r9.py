# quali fondi portano il segnale: per fondo e per gruppo, somma a 63 giorni
from lib import *
from r8 import *
n63=lambda Z,h=63: Z.rolling(h,min_periods=h//2).sum()/h**.5/1.5
ZF=zflu(F,P)
mappa={"EUR":["EZU","EWG","EWQ","EWI","EWP","EWN","EWO","EWK","EFNL","FEZ","EUFN","IEV","IEUR","HEZU","EPV","UPV","ULE","EUO"],"JPY":["EWJ","SCJ","HEWJ","EWV","EZJ","YCS","YCL"],"GBP":["EWU","EWUS"],"AUD":["EWA","EPP"],"CHF":["EWL"],"SEK":["EWD"],"CAD":["EWC"],"NZD":["ENZL"],"NOK":["ENOR"]}
if __name__=="__main__":
    for v,l in mappa.items():
        for x in l: riga(f"{v} {x}",n63(ZF[[x]].rename(columns={x:v})),[v])
    for x in ("EFA","IEFA","HEFA","ACWX","HAWX","SCZ","HSCZ","SPDW","CWI","IEV","IEUR","EPP","EEM","IEMG","HEEM","IGOV","BWX","ISHG","EFO","EFU","EFZ","EMB","LEMB","TLT","IEF","SHY","AGG","TIP","IVV","IWM","GLD","IAU","ACWI"):
        riga(f"tutte G9 con {x}",n63(pd.DataFrame({v:ZF[x] for v in G9})),G9)
