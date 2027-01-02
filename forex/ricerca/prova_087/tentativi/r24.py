# altre fonti da mettere accanto ai flussi: borse relative, fine mese, ritorno lento, interessi, posizioni, titoli a due anni
from lab import *
nav,q=b.fondi(); rr=pd.concat([rb.loc["2003":"2015"],r.loc["2016":"2020"]])
PF={"EUR":"EZU","GBP":"EWU","AUD":"EWA","JPY":"EWJ","CHF":"EWL","CAD":"EWC","SEK":"EWD","MXN":"EWW","ZAR":"EZA","SGD":"EWS"}
fx=pb.reindex(nav.index,method="ffill"); loc=pd.DataFrame({v:np.log(nav[f]).diff()-np.log(fx[v]).diff().fillna(0) for v,f in PF.items()}); us=np.log(nav["IVV"]).diff()
REL=loc.sub(us,axis=0)
def xs2(s_,cols):
    s_=s_[cols]; k=s_.sub(s_.mean(axis=1),axis=0); k=k.div(k.std(axis=1),axis=0); return k
def port(sg,cols,xs_=True):
    k=b.noti(sg[cols].dropna(how="all"),rr.index,1); y=rr[cols]; v=y.rolling(120,min_periods=40).std().shift(2).bfill(); k=k.sub(k.mean(axis=1),axis=0) if xs_ else k
    return ((k.clip(-2.5,2.5)/v)*y).sum(axis=1)*.006/len(cols)
g7="EUR GBP AUD JPY CHF CAD SEK".split()
if __name__=="__main__":
    Z=lambda x:x/x.rolling(500,min_periods=120).std()
    for h in (): riga(f"borsa relativa {h} XS",port(Z(REL.rolling(h).sum()),g7)); riga(f"borsa relativa {h} TS",port(Z(REL.rolling(h).sum()),g7,False))
    lf=np.log(fx)
    for h in (): s_=-(lf-lf.shift(h)); riga(f"ritorno lento {h} XS",port(Z(s_),g7)); riga(f"ritorno lento {h} TS",port(Z(s_),g7,False))
    # fine mese: rendimento relativo del mese fino a 4 giorni prima della fine -> ultimi giorni
    g=rr.index; m=pd.Series(g,index=g).groupby([g.year,g.month]); fine=m.transform("size")-m.cumcount()       # 1 = ultimo giorno del mese
    mtd=REL.groupby([REL.index.year,REL.index.month]).cumsum(); k=b.noti(mtd,g,2)
    for a,e in ((5,4),(4,2),(3,2),(3,1),(2,1),(2,2),(1,1)):
        ma=((fine<=a)&(fine>=e)).to_numpy()
        # blocca il segnale al primo giorno della finestra
        y=rr[g7]; w=-(Z(mtd).pipe(b.noti,g,2)[g7]).clip(-2.5,2.5).fillna(0).mul(ma.astype(float),axis=0); riga(f"fine mese {a}-{e}: contro la borsa forte TS",(w*y).sum(axis=1)/7); wx=w.sub(w.mean(axis=1),axis=0); riga(f"   XS",(wx*y).sum(axis=1)/7)
    t=ar.tassi(); ca=pd.DataFrame({v:t[v]-t["USD"] for v in V16 if v in t}); ry=r.loc["2016":"2020"]
    for cols,n in ((G9,"G9"),(V16,"V16")):
        kk=ca[[c for c in cols if c in ca]].reindex(ry.index,method="ffill"); w=xs(kk); riga(f"interessi XS {n}",(w*ry[w.columns]).sum(axis=1)); 
    c=ar.posizioni(); 
    for nome,(l,s_) in {"gestori":("asset_mgr_positions_long","asset_mgr_positions_short"),"fondi leva":("lev_money_positions_long","lev_money_positions_short"),"piccoli":("nonrept_positions_long_all","nonrept_positions_short_all")}.items():
        net=((c[l]-c[s_])/c["open_interest_all"]).to_frame("x").assign(v=c.valuta,m=c.martedi).pivot(index="m",columns="v",values="x"); net.index=net.index+pd.Timedelta(days=6)
        for h in (1,4,13): 
            dz=net.diff(h); dz=dz/dz.rolling(104,min_periods=26).std(); kk=dz.reindex(ry.index,method="ffill"); cols=[x for x in net.columns]; vv=ry[cols].rolling(120,min_periods=40).std().shift(2).bfill(); riga(f"posizioni {nome} cambio {h} sett TS",(kk[cols].clip(-2,2)/vv*ry[cols]).sum(axis=1)*.006/8)
    y2=ar.rendimenti(); dd=pd.DataFrame({v:y2[v]-y2["USD"] for v in y2 if v!="USD"}).ffill()
    for h in (1,5,21,63): kk=b.noti(dd.diff(h)/dd.diff(h).rolling(250,min_periods=60).std(),ry.index,1); riga(f"due anni cambio {h} TS",(kk.clip(-2,2)*ry[kk.columns]).sum(axis=1)/5); riga(f"   solo euro",(kk["EUR"].clip(-2,2)*ry["EUR"]))
