# la folla che compra azioni lontane: contro australiano, neozelandese, canadese; gruppi larghi invece della sola Cina
from r29 import *
import r29, r31
r29.rr=pd.concat([rb.loc["2007":"2015"],r.loc["2016":"2020"]])
uk=lambda l:["uk_"+k for k in l.split()]
v3=["AUD","NZD","CAD"]; C=lambda z,v=v3: r31.C(z,v); u=lambda x:x/x["2008":].std()
GG={"Cina":["FXI","MCHI","GXC"],"Cina+HK":["FXI","MCHI","GXC","EWH"],"Asia emergente usa":["FXI","MCHI","GXC","EWH","EWT","EWY","THD","EIDO","EWM","INDA"],"emergenti usa larghi":["EEM","IEMG","SPEM"],"tutti emergenti e Cina usa":["FXI","MCHI","GXC","EEM","IEMG","SPEM","EWT","EWY","EWH"],
"casa usa":["IVV","IWM"],"Giappone eu":uk("251866 251867 253742 253732"),"mondo eu":uk("251881 251882"),"Cina eu":uk("251798"),"emergenti eu":uk("251857 251858"),"Giappone usa":["EWJ","SCJ"]}
Zz={k:s.tipico(l) for k,l in GG.items()}
if __name__=="__main__":
    for k,z in Zz.items(): riga2(k,C(z))
    T,Rr=ramo_T(),ramo_R(); b0=u(T)+u(Rr)
    def me_(l): return s._scala(pd.DataFrame({k:Zz[k] for k in l}).mean(axis=1))
    for n,l in (("folla 1: Cina casa JPeu mondo",["Cina","casa usa","Giappone eu","mondo eu"]),("folla 2: + emergenti",["Cina","casa usa","Giappone eu","mondo eu","emergenti usa larghi","emergenti eu"]),("Cina+mondo",["Cina","mondo eu"]),("Cina + folla",["Cina","Cina","casa usa","Giappone eu","mondo eu"])):
        z=pd.DataFrame({f"{k}{i}":Zz[k] for i,k in enumerate(l)}).mean(axis=1); z=s._scala(z); x=C(z); riga2(n,x); riga2("   T+R+.5",b0+.5*u(x)); riga2("   su tutte le 9",C(z,G9))
