# ogni fondo europeo per conto suo nel programma che impara; oscillazioni miste; pesi diversi per finestra
import io, contextlib
from r56 import *
import r56, r53
E1=[f for f in s.EUROPA if f in ("EZU","EWG","EWQ","EWI","EWP","EWN","EWO","EWK","FEZ","EUFN","IEV","EWU","EWL","EWD")]
Gf={**G,**{f"f{f}":s.tipico([f]).fillna(0) for f in E1}}
bs={"A":"EUR-USD EUR-X","B":"EUR-USD","C":"X-USD"}
if __name__=="__main__":
    for al in (1e5,3e5,1e6): gira(f"gruppo piu' 14 fondi uno per uno, freno {al:.0e}",al=al,G=Gf,gruppi={**bs,**{f"f{f}":"EUR-USD EUR-X" for f in E1}})
    for al in (1e5,3e5,1e6): gira(f"solo 14 fondi uno per uno, freno {al:.0e}",al=al,G=Gf,gruppi={"B":"EUR-USD","C":"X-USD",**{f"f{f}":"EUR-USD EUR-X" for f in E1}})
    for n,l in (("paesi euro",["EWG","EWQ","EWI","EWP","EWN","EWO","EWK"]),("regionali",["EZU","FEZ","IEV","EUFN"]),("non euro",["EWU","EWL","EWD"])): Gf["T_"+n]=s.tipico(l).fillna(0)
    gira("tre sottogruppi europei",G=Gf,gruppi={"T_paesi euro":"EUR-USD EUR-X","T_regionali":"EUR-USD EUR-X","T_non euro":"EUR-USD EUR-X","B":"EUR-USD","C":"X-USD"})
    # dollari invece di tipizzati, e i due insieme
    def doll(l): q=s.giorni_di_borsa(); a=pd.DataFrame({n:F[n] for n in l}).reindex(q).sum(axis=1); c=pd.DataFrame({n:P[n] for n in l}).reindex(q).sum(axis=1); return s._scala(s._scala(a/c).clip(-4,4))
    Gd={**G,"A$":doll(s.EUROPA),"B$":doll(s.AMERICA).fillna(0),"C$":doll(CINA)}
    gira("flussi in dollari sul patrimonio",G=Gd,gruppi={"A$":bs["A"],"B$":bs["B"],"C$":bs["C"]}); gira("tipizzati e in dollari insieme",G=Gd,gruppi={**bs,"A$":bs["A"],"B$":bs["B"],"C$":bs["C"]})
    # entrate e uscite separate
    Gs={**G}
    for g in "ABC": Gs[g+"+"]=G[g].clip(lower=0)-G[g].clip(lower=0).rolling(500,min_periods=120).mean(); Gs[g+"-"]=G[g].clip(upper=0)-G[g].clip(upper=0).rolling(500,min_periods=120).mean()
    gira("entrate e uscite separate",G=Gs,gruppi={k+x:v for k,v in bs.items() for x in "+-"}); gira("meno la media di 500 giorni",G={k:(v-v.rolling(500,min_periods=120).mean()) for k,v in G.items()})
