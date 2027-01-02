# quanto e' raro il ramo Cina fra tutti i gruppi di fondi; blocco europeo; fine trimestre; ritardi
from r29 import *
import r29, r31
r29.rr=rr2=pd.concat([rb.loc["2007":"2015"],r.loc["2016":"2020"]])
from r21 import GR
v3=["AUD","NZD","CAD"]; Yv=sum((rr2[v]/rr2[v].rolling(120,min_periods=40).std().shift(2).bfill()) for v in v3).fillna(0)*.01/3**.5
nomi=[g for g in GR if g not in ("A","B","EUO-ULE","YCS")]
K=pd.DataFrame({g:b.noti(s.somma(s.tipico([x for x in GR[g] if x in ZF])).dropna(),rr2.index).clip(-2,2).fillna(0) for g in nomi})["2008":]; y=Yv["2008":].to_numpy()
f=lambda M: (M*y[:,None]).mean(0)/(M*y[:,None]).std(0)*260**.5
sr=pd.Series(f(K.to_numpy()),index=nomi).sort_values(); print("SR 2008-2020 contro AUD NZD CAD, estremi:",sr.head(5).round(2).to_dict(),sr.tail(4).round(2).to_dict())
rng=np.random.default_rng(3); mx=[np.nanmax(np.abs(f(np.roll(K.to_numpy(),rng.integers(260,len(K)-260),axis=0)))) for _ in range(1000)]; print("massimo in valore assoluto su segnali spostati: media",round(np.mean(mx),2),"95%",round(np.percentile(mx,95),2),"quota sopra il caso Cina",np.mean(np.array(mx)>=abs(sr["Cina"])))
T,Rr,C3=ramo_T(),ramo_R(),r31.C(["FXI","MCHI","GXC"],v3); u=lambda x:x/x["2008":].std(); x=s.somma(s._scala(zA-zB)); BL={v:gamba(x,rr2[v]) for v in ("GBP","SEK","NOK","PLN","CZK","HUF")}
Tb=u(T)+.4*(u(BL["GBP"])+u(BL["SEK"])+u(BL["NOK"]))
for n,z in (("T",T),("T blocco",Tb),("T+R",u(T)+u(Rr)),("T blocco+R",u(Tb)+u(Rr)),("T+R+.5C",u(T)+u(Rr)+.5*u(C3)),("T blocco+R+.5C",u(Tb)+u(Rr)+.5*u(C3)),("1.3T+R+.6C",1.3*u(T)+u(Rr)+.6*u(C3)),("1.3Tb+R+.6C",1.3*u(Tb)+u(Rr)+.6*u(C3))): riga2(n,z)
# ritardi in piu' sull'entrata
for lag in (0,1,2,3,5,10,20):
    k=lambda sig,y: gamba(sig.shift(lag),y); t=k(x,rr2["EUR"]); q=sum(k(s.somma(s._scala(PR[v].fillna(0)-zA)),rr2[v]-rr2["EUR"]) for v in ("AUD","CAD","JPY","NZD"))/2; w=sum(k(-s.somma(s.tipico(["FXI","MCHI","GXC"])),rr2[v]) for v in v3)/3**.5; riga2(f"T+R+.5C, {lag} giorni dopo",u(t)+u(q)+.5*u(w))
# senza i flussi di fine trimestre
g=zA.index; fq=(g.month%3==0)&(g+pd.tseries.offsets.BDay(4)>g+pd.offsets.QuarterEnd(0)); za,zb=zA.where(~fq,0),zB.where(~fq,0); riga2("T senza fine trimestre",gamba(s.somma(s._scala(za-zb)),rr2["EUR"])); za,zb=zA.where(fq,0),zB.where(fq,0); riga2("T solo fine trimestre",gamba(s.somma(s._scala(za-zb)),rr2["EUR"]))
# solo entrate, solo uscite
riga2("T solo entrate",gamba(s.somma(s._scala(zA.clip(lower=0)-zA.clip(lower=0).rolling(250,min_periods=100).mean())),rr2["EUR"])); riga2("T solo uscite",gamba(s.somma(s._scala(zA.clip(upper=0)-zA.clip(upper=0).rolling(250,min_periods=100).mean())),rr2["EUR"]))
# un fondo alla volta tolto
mi=[]
for n in s.EUROPA: z=s.tipico([x_ for x_ in s.EUROPA if x_!=n]); q=gamba(s.somma(s._scala(z-zB)),rr2["EUR"]); mi.append((n,sh(q,"2008","2015"),sh(q,"2016","2020")))
d=pd.DataFrame(mi).set_index(0); print("togliendo un fondo alla volta: 08-15 da",d[1].min().round(2),"a",d[1].max().round(2),"| 16-20 da",d[2].min().round(2),"a",d[2].max().round(2), d[2].idxmin())
