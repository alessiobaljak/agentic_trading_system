# la ricetta che impara con in piu' il Giappone comprato dagli europei sulle valute delle materie prime, motore vero
from r54 import *
GIAP=["uk_251866","uk_251867","uk_253742","uk_253732"]; f0,c0=im._flussi,dict(im.COPPIE)
def f1(gi,extra):
    o=f0(gi)
    for k,l in extra.items():
        x=s.tipico(l)
        for h in im.FINESTRE: o[k,h]=b.noti((x.rolling(h,min_periods=max(1,h//2)).sum()/(1.5*h**.5)).dropna(),gi).clip(-3,3).fillna(0)
    return o
def prova(nome,extra,dove):
    im._flussi=lambda gi: f1(gi,extra); im.COPPIE={k:(a,c,t+dove if t=="C" else t) for k,(a,c,t) in c0.items()}; x=r_(nome,ri.quote_imparate(.16))["serie"]; im._flussi,im.COPPIE=f0,c0
    q=x.copy(); q[(q.index>="2020-02-20")&(q.index<="2020-04-10")]=0; print("      senza marzo 2020: sharpe",round(esame.sharpe(q),2),"2020",round(100*((1+q["2020"]).prod()-1),1)); return x
if __name__=="__main__":
    prova("ricetta 1",{}, ""); prova("+ Giappone eu",{"J":GIAP},"J"); prova("+ Giappone eu, casa, mondo",{"J":GIAP,"K":["IVV","IWM"],"M":["uk_251881","uk_251882"]},"JKM"); prova("+ Giappone eu, due fondi vecchi",{"J":GIAP[:2]},"J"); prova("+ Giappone usa",{"J":["EWJ","SCJ"]},"J")
    prova("+ tutti gli azionari",{"J":GIAP,"K":["IVV","IWM"],"M":["uk_251881","uk_251882"],"N":["EEM","IEMG","SPEM"],"O":["EWH"],"P":["EWA"],"Q":["EWC"],"R":["EWJ","SCJ"],"S":["EFA","IEFA","SCZ","ACWX"],"T":["EWT","EWY","THD","EIDO","EWM","INDA","EWS"],"U":["EWZ","ILF","EWW"]},"JKMNOPQRSTU")
