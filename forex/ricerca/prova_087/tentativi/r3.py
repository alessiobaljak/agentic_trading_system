# Norvegia: clienti -> corona contro euro, dollaro, corona svedese; settimana nota dal giovedi'
from lib import *
d=fl.norvegia(); r,_=R()
mer=d.index+pd.Timedelta(days=4); lav=b.lavorativi(); k=pd.DatetimeIndex([x if (x-pd.Timedelta(days=1)) in lav else x+pd.Timedelta(days=1) for x in mer])
g=r.index; pos=k.searchsorted(g,side="right")-1
rb,_=RB(); rb=rb.loc["2011":"2015"]
ris=[]
for c in d.columns:
    if d[c].notna().mean()<.7: continue
    for h in (1,2,4,8,13,26,52):
        x=d[c].fillna(0).rolling(h).sum(); z=(x-0*x.rolling(104,min_periods=40).mean())/x.rolling(104,min_periods=40).std(); z2=(x-x.rolling(104,min_periods=40).mean())/x.rolling(104,min_periods=40).std()
        for nz,zz in (("z",z),("dz",z2)):
            for contro in ("EUR","USD","SEK"):
                o=[]
                for rr in (rb,r.loc["2016":]):
                    p=k.searchsorted(rr.index,side="right")-1; s=pd.Series(zz.to_numpy()[np.maximum(p,0)],index=rr.index).where(p>=0)
                    y=rr["NOK"]-(rr[contro] if contro!="USD" else 0); x=-s.clip(-2,2)*y; o+= [sh(x)] if rr is rb else [sh(x),sh(x,"2016","2018"),sh(x,"2019","2020")]
                ris.append((c,h,nz,contro,*o))
t=pd.DataFrame(ris,columns="serie h tipo contro 11-15 16-20 16-18 19-20".split()).round(2)
t["min"]=t[["11-15","16-18","19-20"]].min(axis=1); t["max"]=t[["11-15","16-18","19-20"]].max(axis=1)
print(len(t)); print(t.sort_values("min",ascending=False).head(14).to_string()); print(t.sort_values("max").head(14).to_string())
