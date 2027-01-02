# segnali uno per uno: tabella di Sharpe per periodi
from lib import *
from forex.ricerca.prova_087 import segnali as s
f,p=s.per_valuta(); r,_=R(); rb,_=RB(); cal=r.index
PER=[("rb","2003","2008"),("rb","2009","2012"),("rb","2013","2015"),("r","2016","2018"),("r","2019","2020")]
def z(x,n=500): return (x-x.rolling(n,min_periods=120).mean()*0)/x.rolling(n,min_periods=120).std()
def prova(nome,sig,cols,modo="xs",base_=None):
    out=[]
    for q,a,e in PER:
        rr=(r if q=="r" else rb).loc[a:e]; sg=b.noti(sig[[c for c in cols if c in sig.columns]],rr.index)
        w=xs(sg) if modo=="xs" else sg.clip(-2,2).fillna(0)
        x=(w*rr[w.columns]).sum(axis=1); out.append(sh(x) if (w!=0).any(axis=1).mean()>.05 else np.nan)
    print(f"{nome:34s}"," ".join(f"{v:6.2f}" for v in out),flush=True)
EOFF=1
F,P=b.dollari_e_patrimonio()
nav,q=b.fondi()
def coppia(piu,meno,h):
    a=F[piu].fillna(0).sum(axis=1).rolling(h).sum()-F[meno].fillna(0).sum(axis=1).rolling(h).sum(); return a/sum(P[x].fillna(0) for x in piu+meno).replace(0,np.nan).rolling(h).mean()
if __name__=="__main__":
    print("periodi: 03-08 09-12 13-15 BCE | 16-18 19-20")
    for h in (1,5,21,63,126,250):
        prova(f"XS G9 flusso h{h}",s.rapporto(f,p,h),G9); prova(f"TS G9 flusso z h{h}",z(s.rapporto(f,p,h)),G9,"ts"); prova(f"XS V16 flusso z h{h}",z(s.rapporto(f,p,h)),V16)
    for h in (1,5,21,63,126,250):
        prova(f"HEWJ-EWJ yen h{h}",z(coppia(["EWJ"],["HEWJ"],h)).to_frame("JPY"),["JPY"],"ts"); prova(f"EZU-HEZU euro h{h}",z(coppia(["EZU"],["HEZU"],h)).to_frame("EUR"),["EUR"],"ts")
        x=z(coppia(["EFA","IEFA","ACWX","SCZ"],["HEFA","HAWX","HSCZ"],h)); prova(f"EFA-HEFA tutte G9 h{h}",pd.DataFrame({v:x for v in G9}),G9,"ts")
        prova(f"euro 1x/2x contrari EUO h{h}",z(coppia(["EUO","EUFX"],["ULE"],h)).to_frame("EUR"),["EUR"],"ts"); prova(f"yen contrari YCS h{h}",z(coppia(["YCS"],["YCL"],h)).to_frame("JPY"),["JPY"],"ts")
        uk=lambda x:["uk_"+y for y in x]
        x=z(coppia(uk(["251900","253743","251882"]),uk(["251903","251904","251891","251892"]),h)); prova(f"europei senza-con cop. vendo euro h{h}",-x.to_frame("EUR"),["EUR"],"ts"); prova(f"europei vendo sterline h{h}",-z(coppia(uk(["251900","251882"]),uk(["251904","251892"]),h)).to_frame("GBP"),["GBP"],"ts")
        for nome,fo in (("EFA+IEFA+IEMG+EEM+ACWX estero",["EFA","IEFA","IEMG","EEM","ACWX","IEV","EPP","SCZ","SPDW","SPEM","CWI"]),("TLT+IEF+SHY+AGG titoli",["TLT","IEF","SHY","AGG"]),("GLD+IAU oro",["GLD","IAU"]),("EMB+LEMB",["EMB","LEMB"]),("HYG",["HYG"]),("IVV+IWM",["IVV","IWM"]),("IGOV+BWX+ISHG",["IGOV","BWX","ISHG"]),("EEM+IEMG",["EEM","IEMG","SPEM"]),("FXI+MCHI+GXC",["FXI","MCHI","GXC"]),("EWZ+ILF",["EWZ","ILF"]),("EWT EWY",["EWT","EWY"]),("INDA EIDO THD EWM",["INDA","EIDO","THD","EWM"])):
            y=z(coppia(fo,[],h)); prova(f"{nome} -> tutte contro USD h{h}",pd.DataFrame({v:y for v in G9}),G9,"ts")
            ris=pd.DataFrame({**{v:y for v in ("AUD","NZD","CAD","NOK","SEK")},**{v:-2.5*y for v in ("JPY","CHF")}}); prova(f"{nome} -> rischiose contro sicure h{h}",ris,list(ris.columns),"ts")
        prova(f"austr contrari CROC h{h}",z(coppia(["CROC"],[],h)).to_frame("AUD"),["AUD"],"ts")
