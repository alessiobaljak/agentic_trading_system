# la folla senza scegliere: tutti i fondi azionari non europei insieme, contro le valute delle materie prime
from r36 import *
from forex.ricerca.prova_087 import flussi as fl
US_=["FXI","MCHI","GXC","EWH","EWT","EWY","THD","EIDO","EWM","INDA","EWS","EEM","IEMG","SPEM","EWZ","ILF","EWW","EZA","TUR","EWJ","SCJ","EWA","EPP","EWC","IVV","IWM","EFA","IEFA","SCZ","ACWX","SPDW","CWI","ACWI","IXUS"]; EU_=uk("251866 251867 253742 253732 251881 251882 251857 251858 251851 251871 251874 251875 251877 251878 251879 253735 253734 253721 251798")
EM_=["FXI","MCHI","GXC","EWH","EWT","EWY","THD","EIDO","EWM","INDA","EEM","IEMG","SPEM","EWZ","ILF","EWW","EZA","TUR","EWS"]
if __name__=="__main__":
    T,Rr=ramo_T(),ramo_R(); b0=1.3*u(T)+u(Rr)
    for n,l in (("tutti usa fuori Europa",US_),("tutti europei fuori Europa",EU_),("tutti e due",US_+EU_),("emergenti usa tutti",EM_),("Asia usa",["FXI","MCHI","GXC","EWH","EWT","EWY","THD","EIDO","EWM","INDA","EWS"]),("Cina",["FXI","MCHI","GXC"])):
        z=s.tipico(l); riga2(n,C(z)); riga2("   su tutte le 9 contro USD",C(z,G9)); riga2("   JPY",C(z,["JPY"])); riga2("   insieme 1.3T+R+.5",b0+.5*u(C(z)))
    # la Cina depurata dal resto: quanto e' suo
    zc=s.tipico(["FXI","MCHI","GXC"]); za=s.tipico([x for x in EM_ if x not in("FXI","MCHI","GXC")]); riga2("Cina meno altri emergenti",C(s._scala(zc-za))); riga2("altri emergenti",C(za))
    for h in (1,2,3): riga2(f"Cina, {['2008-11','12-15','16-20'][h-1]}",C(zc)) if h==0 else None
