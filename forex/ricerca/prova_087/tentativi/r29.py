# varianti della ricetta su 2008-2015 (cambi BCE) e 2016-2020
import warnings; warnings.filterwarnings("ignore")
from lab import *
from forex.ricerca.prova_087 import segnali as s
zA=s.tipico(s.EUROPA); zB=s.tipico(s.AMERICA).fillna(0); PR={v:s.tipico(l) for v,l in s.PROPRI.items()}
rr=pd.concat([rb.loc["2005":"2015"],r.loc["2016":"2020"]])
def gamba(sig,y,tetto=2.0,nv=120):
    k=b.noti(sig.dropna(),rr.index).clip(-tetto,tetto).fillna(0); v=y.rolling(nv,min_periods=min(nv,40)).std().shift(2).bfill(); return k/v*y*.01
def ramo_T(hh=s.FINESTRE,tetto=2.0,a=zA,c=zB,pb_=1.0,nv=120): return gamba(s.somma(s._scala(a-pb_*c),hh),rr["EUR"],tetto,nv)
def ramo_R(hh=s.FINESTRE,tetto=2.0,l=("AUD","CAD","JPY","NZD"),a=zA,k=1.0,nv=120): return sum(gamba(s.somma(s._scala(PR[v].fillna(0)-k*a),hh),rr[v]-rr["EUR"],tetto,nv) for v in l)/len(l)**.5
def riga2(nome,x): print(f"{nome:30s} 08-15 {sh(x,'2008','2015'):5.2f} 16-20 {sh(x,'2016','2020'):5.2f} 08-20 {sh(x,'2008','2020'):5.2f} | min {anni(x['2008':]).min():5.1f} |"," ".join(f"{v:4.1f}" for v in anni(x["2008":])))
if __name__=="__main__":
    T,Rr=ramo_T(),ramo_R(); riga2("T",T); riga2("R",Rr); riga2("T+R",T+Rr); print("legame",round(T["2008":].corr(Rr["2008":]),2))
    for n,hh in (("5-21",(5,10,21)),("21-63",(21,42,63)),("42-126",(42,63,126)),("10-63",(10,21,42,63)),("3-250",(3,5,10,21,42,63,126,250)),("5-63",(5,10,21,42,63)),("42",(42,))): riga2(f"finestre {n}",ramo_T(hh)+ramo_R(hh))
    for t in (1,1.5,3,5): riga2(f"tetto {t}",ramo_T(tetto=t)+ramo_R(tetto=t))
    for nv in (20,60,250): riga2(f"oscillazione {nv}",ramo_T(nv=nv)+ramo_R(nv=nv))
    for w in (.5,1.5,2): riga2(f"T x{w}",w*T+Rr)
    for l in (("AUD","CAD"),("AUD","CAD","JPY"),("AUD","CAD","NZD"),("AUD","CAD","JPY","NZD","CHF"),("AUD","CAD","JPY","CHF"),("AUD","CAD","JPY","NZD","CHF","MXN","SGD","ZAR")): riga2("R "+" ".join(l),T+ramo_R(l=l))
    for p_ in (0,.5,2): riga2(f"peso America {p_}",ramo_T(pb_=p_)+Rr)
    for k in (0,.5,2): riga2(f"peso Europa in R {k}",T+ramo_R(k=k))
    riga2("T con A su tutti gli incroci",T+sum(gamba(s.somma(s._scala(-zA-zB*0)),rr[v]-rr["EUR"]) for v in ("AUD","CAD","JPY","NZD"))/2)
    riga2("incroci con A e B",T+sum(gamba(s.somma(s._scala(PR[v].fillna(0)-zA+.5*zB)),rr[v]-rr["EUR"]) for v in ("AUD","CAD","JPY","NZD"))/2)
