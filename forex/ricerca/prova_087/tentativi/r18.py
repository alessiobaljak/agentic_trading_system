from lab import *
Bz=B.fillna(0); HH=(5,10,21,42,63,126); G=std(A+Bz); x=MH(G,HH)
def paniere(sig,pesi,tetto=2.0):
    o=[]
    for rr in (rb.loc["2003":"2015"],r.loc["2016":"2020"]):
        k=b.noti(sig.dropna(),rr.index).clip(-tetto,tetto).fillna(0); y=sum(w*rr[c] for c,w in pesi.items()); v=y.rolling(120,min_periods=40).std().shift(2).bfill(); o.append(k/v*y*.01)
    return pd.concat(o)
if __name__=="__main__":
    P_={"EUR":{"EUR":1},"EUR+GBP+SEK":{"EUR":.6,"GBP":.2,"SEK":.2},"EUR+SEK+NOK+GBP+CHF":{"EUR":.5,"GBP":.125,"SEK":.125,"NOK":.125,"CHF":.125},"EUR -.3 JPY":{"EUR":1,"JPY":-.3},"EUR -.3 CHF":{"EUR":1,"CHF":-.3},"EUR -.2JPY-.2CHF-.1CAD-.1AUD":{"EUR":1,"JPY":-.2,"CHF":-.2,"CAD":-.1,"AUD":-.1},"EUR - quattro":{"EUR":1,"JPY":-.25,"CHF":-.25,"CAD":-.25,"AUD":-.25},"SEK":{"SEK":1},"EUR SEK -CAD-AUD":{"EUR":.7,"SEK":.3,"AUD":-.25,"CAD":-.25}}
    for n,w in P_.items(): riga(n,paniere(x,w))
    riga("EUR tetto 3",paniere(x,{"EUR":1},3)); riga("EUR tetto 1",paniere(x,{"EUR":1},1))
    glob=std(ZF[["EWA","EWC","EWJ","SCJ","EPP","EWS","EWH","EWY","EWT","EEM"]].mean(axis=1)); riga("non Europa -> EUR",paniere(MH(glob,HH),{"EUR":1})); riga("A - non Europa -> EUR",paniere(MH(std(A-glob),HH),{"EUR":1})); riga("A+B-non Europa",paniere(MH(std(A+Bz-glob),HH),{"EUR":1}))
    ivv=std(ZF[["IVV","IWM"]].mean(axis=1)); riga("americani in casa -> -EUR",paniere(-MH(ivv,HH),{"EUR":1})); riga("A+B - americani in casa",paniere(MH(std(A+Bz-ivv),HH),{"EUR":1}))
    cop=std(ZF[["uk_251903","uk_251904"]].mean(axis=1)); riga("controllo: S&P coperto -> -EUR",paniere(-MH(cop,HH),{"EUR":1})); riga("HEZU -> EUR",paniere(MH(std(ZF["HEZU"]),HH),{"EUR":1})); riga("A-HEZU",paniere(MH(std(A-std(ZF["HEZU"]).fillna(0)),HH),{"EUR":1}))
