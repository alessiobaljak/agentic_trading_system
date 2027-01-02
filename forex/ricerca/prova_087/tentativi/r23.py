# Norvegia in ordine: chi compra corone e cosa succede dopo (contro meta' euro e meta' svedese)
from lab import *
d=fl.norvegia(); lav=b.lavorativi()
def noto_no(ix):
    o=[]
    for x in ix:
        m=x+pd.Timedelta(days=3); o.append(m+pd.Timedelta(days=1) if m in lav and (m.month,m.day) not in ((5,1),(5,17)) else m+pd.Timedelta(days=2))
    return pd.DatetimeIndex(o)
K=noto_no(d.index)
rr=pd.concat([rb.loc["2011":"2015"],r.loc["2016":"2020"]]); pos=K.searchsorted(rr.index,side="right")-1
Yn={"EUR+SEK":rr["NOK"]-.5*rr["EUR"]-.5*rr["SEK"],"SEK":rr["NOK"]-rr["SEK"],"EUR":rr["NOK"]-rr["EUR"],"USD":rr["NOK"]}
def segnale(c,h,centro=True):
    x=-d[c].rolling(h).sum(); m=x.rolling(104,min_periods=40); z=(x-(m.mean() if centro else 0))/m.std(); s=pd.Series(z.to_numpy()[np.maximum(pos,0)],index=rr.index).where(pos>=0); return s.clip(-2,2).fillna(0)
def val(s,y): v=y.rolling(120,min_periods=40).std().shift(2).bfill(); return s*y/v*.006
if __name__=="__main__":
    for c in d.columns:
        if d[c].isna().mean()>.1: continue
        o=[]
        for h in (1,2,4,8,13): x=val(segnale(c,h),Yn["EUR+SEK"]); o.append(f"{h}: {sh(x,'2011','2015'):5.2f} {sh(x,'2016','2018'):5.2f} {sh(x,'2019','2020'):5.2f}")
        print(f"{c:28s}"," | ".join(o))
    for nome,f_ in (("esteri - norvegesi",lambda h:segnale("Tab1_esteri",h)-segnale("Tab1_norvegesi",h)),("esteri media 1-8",lambda h:None)):
        for y in Yn:
            s_=sum(f_(h) for h in (1,2,4,8))/4 if nome.startswith("esteri -") else sum(segnale("Tab1_esteri",h) for h in (1,2,4,8))/4; riga(f"{nome} {y}",val(s_,Yn[y]))
