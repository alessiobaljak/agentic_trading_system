# gambe in piu' costruite con la stessa logica: flussi propri contro dollaro, propri piu' Europa sulle valute europee
from r46 import *
base0=seg(1,.4,.52,.30); inv=1/Yp.rolling(120,min_periods=40).std().shift(2).bfill()
def c_(z,Y=Yp): i=1/Y.rolling(120,min_periods=40).std().shift(2).bfill(); return (z*i*Y).sum(axis=1)*.01
x0=c_(base0); riga2("ricetta 1 veloce",x0); u=lambda x:x/x["2008":].std()
ow={v:N(s.somma(PR[v].fillna(0))) for v in ("AUD","CAD","JPY","NZD","MXN","CHF")}; ow["SEK"]=N(s.somma(s.tipico(["EWD"]))); ow["GBP"]=N(s.somma(s.tipico(["EWU","EWUS"]))); ow["CHF"]=N(s.somma(s.tipico(["EWL"]))); ow["NOK"]=N(s.somma(s.tipico(["ENOR"])))
g1=lambda v: c_(pd.DataFrame({v:ow[v]}),pd.DataFrame({v:rr[v]}))
for l in (["AUD","CAD"],["AUD","CAD","NZD","JPY"],["AUD","CAD","MXN"],["SEK","GBP"],["SEK","GBP","CHF"],["AUD","CAD","SEK","GBP","CHF","JPY","NZD"]):
    o=sum(g1(v) for v in l); riga2("propri contro USD "+" ".join(l)[:18],o); 
    for w in (.25,.5): riga2(f"   ricetta 1 + {w}",u(x0)+w*u(o))
# incroci in piu': contro franco, e fra valute fuori Europa
ch=c_(pd.DataFrame({"a":N(s.somma(s._scala(zA-s.tipico(["EWL"]))))}),pd.DataFrame({"a":rr.EUR-rr.CHF})); riga2("EURCHF Europa meno Svizzera",ch); riga2("   ricetta 1 + .25",u(x0)+.25*u(ch)); ch2=c_(pd.DataFrame({"a":at}),pd.DataFrame({"a":rr.EUR-rr.CHF})); riga2("EURCHF atlantico",ch2); riga2("   ricetta 1 + .25",u(x0)+.25*u(ch2)); riga2("   ricetta 1 + .4",u(x0)+.4*u(ch2))
for v in ("SGD","PLN","CZK","HUF","TRY","ZAR","MXN"): q=c_(pd.DataFrame({"a":at}),pd.DataFrame({"a":rr[v]})); riga2(f"atlantico su {v}",q)
