from lib import *
from r8 import *
from r10 import me,m10,S,ZF,EU
def rel(nome,sig,lungo,corto):
    o=[]
    for rr in (rb.loc["2003":"2015"],r.loc["2016":"2020"]):
        k=b.noti(sig,rr.index).clip(-2,2); y=rr[lungo].mean(axis=1)-(rr[corto].mean(axis=1) if corto else 0); v=y.rolling(120,min_periods=40).std().shift(2).bfill(); o.append(k/v*y*.01)
    print(f"{nome:34s} 03-15 {sh(o[0]):5.2f} 16-20 {sh(o[1]):5.2f} |"," ".join(f"{v:5.1f}" for v in pd.concat([anni(x) for x in o]))); return o
if __name__=="__main__":
    for h in (42,63):
        sg=S(me,h)
        rel(f"EUR/USD {h}",sg,["EUR"],[]); rel("EUR/JPY",sg,["EUR"],["JPY"]); rel("EUR/CHF",sg,["EUR"],["CHF"]); rel("EUR/GBP",sg,["EUR"],["GBP"]); rel("EUR/AUD CAD NZD",sg,["EUR"],["AUD","CAD","NZD"]); rel("EUR/SEK NOK",sg,["EUR"],["SEK","NOK"]); rel("EUR/PLN HUF CZK",sg,["EUR"],["PLN","HUF","CZK"]); rel("JPY/USD",sg,["JPY"],[]); rel("SGD/USD",sg,["SGD"],[]); rel("MXN ZAR/USD",sg,["MXN","ZAR"],[]); rel("TRY/USD",sg,["TRY"],[]); rel("DKK/USD",sg,["DKK"],[]); rel("AUD NZD/USD",sg,["AUD","NZD"],[]); rel("CAD/USD",sg,["CAD"],[]); rel("GBP",sg,["GBP"],[]); rel("CHF",sg,["CHF"],[]); rel("SEK",sg,["SEK"],[]); rel("NOK",sg,["NOK"],[])
