# giorno e notte: quanto del segnale si incassa nelle ore di Londra e New York, prezzi a un minuto 2013-2020
from r29 import *
g,P=PO(); CINA=["FXI","MCHI","GXC"]; zB2=s.tipico(s.AMERICA).fillna(0)
N=lambda x: b.noti(x.dropna(),g).clip(-2,2).fillna(0)
at=N(s.somma(s._scala(zA-zB2))); cr={v:N(s.somma(s._scala(zA-PR[v].fillna(0)))) for v in ("AUD","CAD","JPY","NZD")}; ci=-N(s.somma(s.tipico(CINA)))
def coppia_(a,c): return {h:P[a][h]/(P[c][h] if c else 1) for h in range(24)}
L=[("EURUSD","EUR",None,at,1.4),("GBPUSD","GBP",None,at,1.8),("USDSEK","SEK",None,at,3.2),("EURAUD","EUR","AUD",cr["AUD"],2.3),("EURCAD","EUR","CAD",cr["CAD"],2.2),("EURJPY","EUR","JPY",cr["JPY"],1.7),("EURNZD","EUR","NZD",cr["NZD"],2.9),("AUDUSD","AUD",None,ci,2.4),("NZDUSD","NZD",None,ci,2.7),("USDCAD","CAD",None,ci,1.9)]
def f3(x): return " ".join(f"{sh(x,a,e):5.2f}" for a,e in (("2013","2015"),("2016","2018"),("2019","2020"),("2016","2020")))
print("sharpe 13-15, 16-18, 19-20, 16-20 (pb al giorno 16-20)")
for n,a,c,k,sp in L:
    q=coppia_(a,c); tutto=q[8].shift(-1)/q[8]-1; v=tutto.rolling(120,min_periods=40).std().shift(2).bfill(); w=k/v*.01
    print(f"{n} tutto il giorno {f3(w*tutto)} ({(w*tutto)['2016':].mean()*1e4:.2f}) esposizione media {w['2016':].abs().mean():.2f}")
    for h1,h2 in ((8,16),(8,17),(9,16),(9,17),(8,20),(13,20)):
        gi=q[h2]/q[h1]-1; x=w*gi; no=w*tutto-x; net=x-w.abs()*sp*1e-4; print(f"   {h1}-{h2}: {f3(x)} ({x['2016':].mean()*1e4:.2f}) | dopo la spesa {f3(net)} | resto {f3(no)} ({no['2016':].mean()*1e4:.2f})")
