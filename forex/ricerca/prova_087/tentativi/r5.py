# i segnali del 2003-2015 servono nel 2016-2020? tanti segnali, legame fra i due periodi
from lib import *
from r2 import z
from forex.ricerca.prova_087 import segnali as s
F,P=b.dollari_e_patrimonio(); nav,q=b.fondi(); f,p=s.per_valuta(); r,_=R(); rb,pb=RB()
CO=[c for c in V16 if c in f.columns]
sig={}
mom={h:pb[CO].pct_change(h,fill_method=None) for h in (1,5,21,63,126,250)}; volg=pb[CO].pct_change(fill_method=None).rolling(120).std()
Z1=lambda x: x/x.rolling(500,min_periods=120).std()
for h in (1,2,3,5,10,21,42,63,126,250):
    a=s.rapporto(f,p,h)[CO]; sig[f"flusso {h}"]=a; sig[f"flusso z {h}"]=Z1(a)
    n=(f[CO]>0).astype(float)-(f[CO]<0).astype(float); sig[f"giorni su-giu {h}"]=n.rolling(h).sum()
    a2=s.rapporto(f,p,h)[CO]-s.rapporto(f,p,250)[CO]*h/250; sig[f"flusso meno media {h}"]=a2
    # valore del fondo: rendimento del fondo in dollari nello stesso periodo
    if h in mom:
        nn=pd.DataFrame({v:nav[s.GRUPPI[v][0]].pct_change(h,fill_method=None) for v in CO}); sig[f"valore fondo {h}"]=nn; sig[f"cambio {h}"]=-0+mom[h].reindex(nn.index,method="ffill")
        rk=lambda t:t.rank(axis=1).sub(t.rank(axis=1).mean(axis=1),axis=0)
        sig[f"flusso ranghi - valore fondo {h}"]=rk(Z1(a))-rk(nn); sig[f"flusso ranghi + valore {h}"]=rk(Z1(a))+rk(nn)
ris=[]
for n,x in sig.items():
    for modo in ("xs","ts"):
        if n.startswith("flusso ranghi") and modo=="ts": continue
        for lag in (0,):
            o=[]
            for rr,a,e in ((rb,"2003","2009"),(rb,"2010","2015"),(r,"2016","2018"),(r,"2019","2020"),(rb,"2003","2015"),(r,"2016","2020")):
                rr=rr.loc[a:e]; sg=b.noti(x,rr.index); w=xs(sg) if modo=="xs" else Z1(x).pipe(b.noti,rr.index).clip(-2,2).fillna(0); o.append(sh((w*rr[w.columns]).sum(axis=1)))
            ris.append((n,modo,*o))
t=pd.DataFrame(ris,columns="segnale modo 03-09 10-15 16-18 19-20 03-15 16-20".split()).round(2); t.to_csv("/home/user/agentic_trading_system/forex/ricerca/dati/p087/mio/r5.csv")
for m,g in t.groupby("modo"): print(m,len(g),"legame 03-15 / 16-20",round(g["03-15"].corr(g["16-20"]),2),"| 03-09/10-15",round(g["03-09"].corr(g["10-15"]),2),"| 16-18/19-20",round(g["16-18"].corr(g["19-20"]),2))
print(t[t.segnale.str.startswith("flusso")|t.segnale.str.startswith("giorni")].sort_values("16-20",ascending=False).head(22).to_string()); print(t[t.segnale.str.contains("valore|cambio")&~t.segnale.str.contains("flusso")].to_string())
