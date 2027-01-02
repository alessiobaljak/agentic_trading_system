from lab import *
from r18 import paniere
from r25 import A20,B13,uk,tre
HH=(5,10,21,42,63,126); zA=std(ZF[A20].mean(axis=1)); zB=-std(ZF[B13].mean(axis=1)).fillna(0); zB5=-std(ZF[USA].mean(axis=1)).fillna(0)
def dem(x,n): return x-x.rolling(n,min_periods=120).mean().fillna(0)
def prova(nome,s_,v={"EUR":1}): x=paniere(s_,v); riga(nome,x); return x
if __name__=="__main__":
    for n,z in (("A",zA),("B13",zB),("B5",zB5),("A+B13",std(zA+zB)),("A+B5",std(zA+zB5))):
        prova(n,MH(z,HH)); prova(f"{n} meno media 250",MH(dem(z,250),HH)); prova(f"{n} meno media 500",MH(dem(z,500),HH)); prova(f"{n} solo media 500 (direzione fissa)",MH(z.rolling(500,min_periods=120).mean(),HH))
    x=MH(std(zA+zB),HH); k=b.noti(x.dropna(),r.loc["2016":].index).clip(-2,2); print("posizione media 2016-20",k.groupby(k.index.year).mean().round(2).to_dict(),"quota giorni lunghi",(k>0).mean().round(2)); ee=r["EUR"]["2016":]; print("euro comprato e fermo:",round(sh(ee),2),anni(ee).tolist())
    prova("solo lato lungo",x.clip(lower=0)); prova("solo lato corto",x.clip(upper=0))
    sl={"EURUSD":prova("EURUSD",x),"EURCHF":prova("EURCHF",x,{"EUR":1,"CHF":-1}),"EURJPY":prova("EURJPY",x,{"EUR":1,"JPY":-1}),"SEK":prova("SEK",x,{"SEK":1}),"GBP":prova("GBP",x,{"GBP":1}),"EURCAD":prova("EURCAD",x,{"EUR":1,"CAD":-1}),"EURAUD":prova("EURAUD",x,{"EUR":1,"AUD":-1}),"EURNZD":prova("EURNZD",x,{"EUR":1,"NZD":-1}),"CZK":prova("CZK",x,{"CZK":1})}
    print(pd.DataFrame(sl)["2008":].corr().round(2).to_string())
    for n,l in (("EURUSD EURCHF EURJPY",["EURUSD","EURCHF","EURJPY"]),("EURUSD EURCHF",["EURUSD","EURCHF"]),("piu SEK",["EURUSD","EURCHF","EURJPY","SEK"]),("EUR contro 5 + SEK",["EURUSD","EURUSD","EURCHF","EURJPY","EURCAD","EURNZD","SEK"])): 
        d={f"{k}{i}":sl[k] for i,k in enumerate(l)}; riga(n,som(d))
