from r29 import *
rr=pd.concat([rb.loc["2004":"2015"],r.loc["2016":"2020"]])
def riga3(nome,x): print(f"{nome:34s} 05-07 {sh(x,'2005','2007'):5.2f} 08-12 {sh(x,'2008','2012'):5.2f} 13-15 {sh(x,'2013','2015'):5.2f} 16-18 {sh(x,'2016','2018'):5.2f} 19-20 {sh(x,'2019','2020'):5.2f} | 08-20 {sh(x,'2008','2020'):5.2f} |"," ".join(f"{v:4.1f}" for v in anni(x["2005":])))
import r29; r29.rr=rr
def C(l,v="AUD CAD".split(),sg=-1,hh=s.FINESTRE): z=s.tipico(l) if isinstance(l,list) else l; return sum(gamba(s.somma(sg*z,hh),rr[x],2.0) for x in v)/len(v)**.5
if __name__=="__main__":
    TRE=["FXI","MCHI","GXC"]
    for l in (["FXI"],["MCHI"],["GXC"],["uk_251798"],["FXP"],["XPP"],["YXI"],TRE,TRE+["uk_251798"]): riga3("AUD CAD da "+" ".join(l),C(l))
    for l in (["EWH"],["EWT"],["EWY"],["EEM"],["IEMG"],["SPEM"],["INDA"],["EIDO"],["THD"],["EWM"],["EWS"],["EWZ"],["EZA"],["EWW"],["ILF"],["EPP"]): riga3("AUD CAD contro "+" ".join(l),C(l))
    for v in "AUD NZD CAD MXN ZAR SGD NOK SEK EUR GBP JPY CHF PLN TRY HUF CZK".split(): riga3(f"Cina contro {v}/USD",C(TRE,[v]))
    for h in (3,5,10,21,42,63,90,126,190,250): riga3(f"Cina finestra {h}",C(TRE,hh=(h,)))
    for n,v in (("AUD NZD CAD",["AUD","NZD","CAD"]),("AUD NZD CAD SGD NOK",["AUD","NZD","CAD","SGD","NOK"]),("G9",G9)): riga3("Cina "+n,C(TRE,v))
