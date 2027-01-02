# gruppo europeo, flussi depurati dal prezzo, accordo col prezzo
from lib import *
from r8 import *
ZF=zflu(F,P); EU=["EZU","EWG","EWQ","EWI","EWP","EWN","EWO","EWK","FEZ","EUFN","IEV","EWU","EWL","EWD"]; EUR10=["EZU","EWG","EWQ","EWI","EWP","EWN","EWO","EWK","FEZ","IEV"]
def S(x,h): return x.rolling(h,min_periods=h//2).sum()/h**.5/1.5
me=ZF[EU].mean(axis=1); me=me/me.rolling(500,min_periods=120).std(); m10=ZF[EUR10].mean(axis=1); m10=m10/m10.rolling(500,min_periods=120).std()
# quota di giorni: conta solo il segno
if __name__=="__main__":
    for h in (21,42,63,90,126):
        riga(f"EUR media di 10 fondi {h}",S(m10,h).to_frame("EUR"),["EUR"]); riga(f"EUR media di 14 {h}",S(me,h).to_frame("EUR"),["EUR"])
        EUV="EUR GBP CHF SEK NOK".split(); riga(f"5 europee con media14 {h}",S(pd.DataFrame({v:me for v in EUV}),h),EUV)
        x=pd.DataFrame({v:me for v in EUV}); x["GBP"]+=Z["GBP"].fillna(0); x["SEK"]+=Z["SEK"].fillna(0); x["CHF"]+=Z["CHF"].fillna(0); x=x/x.rolling(500,min_periods=120).std(); riga(f"5 europee media14+propri {h}",S(x,h),EUV)
        EUE=EUV+["PLN","HUF","CZK"]; riga(f"PLN HUF CZK con media14 {h}",S(pd.DataFrame({v:me for v in EUE}),h),["PLN","HUF","CZK"]); riga(f"AUD NZD CAD JPY con media14 {h}",S(pd.DataFrame({v:me for v in G9}),h),"AUD NZD CAD JPY".split())
    # depurazione dal rendimento recente del fondo
    R1=nav_ret=b.fondi()[0].pct_change(fill_method=None)
    def depura(fo,lag=(0,1,2,5,10,21)):
        y=ZF[fo]; X=pd.concat([R1[fo].rolling(k or 1).sum() for k in (1,5,21,63)],axis=1); X.columns=range(4); out=pd.Series(np.nan,index=y.index); ok=X.notna().all(axis=1)&y.notna()
        for i in range(500,len(y),63):
            a=ok.iloc[:i]; Xa,ya=X.iloc[:i][a],y.iloc[:i][a]
            if len(ya)<250: continue
            B=np.linalg.lstsq(np.c_[np.ones(len(Xa)),Xa],ya,rcond=None)[0]; j=slice(i,i+63); out.iloc[j]=y.iloc[j]-np.c_[np.ones(len(X.iloc[j])),X.iloc[j].fillna(0)]@B
        return out
    D=pd.DataFrame({fo:depura(fo) for fo in EU}); md=D.mean(axis=1); md=md/md.rolling(500,min_periods=120).std()
    for h in (21,42,63,126): riga(f"5 europee media14 depurata {h}",S(pd.DataFrame({v:md for v in EUV}),h),EUV)
    # accordo col prezzo a 63 giorni
    for h in (42,63):
        sg=S(pd.DataFrame({v:me for v in EUV}),h)
        for k in (21,63,126):
            mm=pb[EUV].pct_change(k,fill_method=None).reindex(sg.index,method="ffill").shift(1)
            riga(f"flusso {h}: prezzo {k} d'accordo",sg.where(np.sign(sg)==np.sign(mm),0),EUV); riga(f"flusso {h}: prezzo {k} contro",sg.where(np.sign(sg)!=np.sign(mm),0),EUV)
            riga(f"prezzo {k} da solo",np.sign(mm),EUV)
