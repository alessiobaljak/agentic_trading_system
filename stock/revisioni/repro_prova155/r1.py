from base import *
import sys
n=netto(); z=zeta(n); e=quote_v1(z); ob=a_T0(e)
zp=pd.read_csv(R/"prova_155/risultati/z_mensile.csv",index_col=0,parse_dates=True)["z"]
print("z: max scarto con la prova",abs(z-zp).max(),len(z),len(zp))
d=conto(ob,*P1); g=leggi(R/"prova_155/risultati/rendimenti_giornalieri.csv")
print("V1 scarto giornaliero max",abs(d.x-g.V1).max(),abs(d.x-g.V1).idxmax().date(),"medio",abs(d.x-g.V1).mean(),"| contanti",abs(d.c-g.contanti).max(),"| SPY",abs(d.spy-g.SPY).max())
e6=quote_v1(z_prezzo()); d6=conto(a_T0(e6),*P1); print("V6 scarto",abs(d6.x-g.V6).max())
def riga(nome,dd_): print(f"{nome:24s}"," ".join(f"{k} {v:.4f}" for k,v in mis(dd_).items()))
for nome,o in (("V1",e),("V6",e6),("V6 senza media",quote_v1(z_prezzo(True))),("V4",e.clip(lower=1)),("V3",e.clip(upper=1)),("V2",(1-.3*z).clip(.5,1.5))):
    x=conto(a_T0(o),*P1); riga(nome+" 16-24",x); riga(nome+" 19-24",x.loc["2019":])
    riga(nome+" 10-15",conto(a_T0(o),*P3))
    s=o[(o.index>="2015-12-01")&(o.index<"2024-12-01")]
    print("   quote",s.round(2).value_counts().to_dict() if nome!="V2" else "","media",round(s.mean(),3),"19-24 media",round(s["2018-12":].mean(),3), s["2018-12":].value_counts().to_dict() if nome!="V2" else "")
print("discesa V1 - SPY", dd(d.x)-dd(d.spy))
for a,s in d.groupby(d.index.year): print(a, f"V1 {np.prod(1+s.x)-1:.4f} SPY {np.prod(1+s.spy)-1:.4f} somma oltre contanti {(s.x-s.c).sum():.4f}", end=" ; ")
print()
sys.path.insert(0,"/home/user/agentic_trading_system"); sys.dont_write_bytecode=True
from stock.ricerca.prova_001 import esame as E
for a in ("2016","2019"):
    s=d.loc[a:]; q=E.esame(s.x,s.spy,contanti=s.c); print(a,q["esame"]["motivi"],{k:round(v,3) for k,v in q["in_vigore"].items()},round(q["confronto_spy"]["probabilita_di_battere_lo_spy"],3),round(q["misure"]["sharpe"],3))
