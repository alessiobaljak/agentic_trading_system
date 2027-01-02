from lab import *
from r18 import paniere
HH=(5,10,21,42,63,126); uk=lambda l:["uk_"+k for k in l.split()]
AA={"A 14 fondi":EU,"A 20 fondi":EU+["EFNL","EIRL","EDEN","ENOR","EWUS","IEUR","IEUS"],"A 20 + HEZU":EU+["EFNL","EIRL","EDEN","ENOR","EWUS","IEUR","IEUS","HEZU"],"A grandi 6":["EZU","EWG","FEZ","IEV","EWU","EUFN"],"A solo euro":["EZU","EWG","EWQ","EWI","EWP","EWN","EWO","EWK","EFNL","EIRL","FEZ"],"A EAFE":["EFA","IEFA","SCZ","EFV","EFG","EFAV","IDV","ACWX","SPDW"]}
BB={"B 5":uk("251900 253743 253740 253744 253745"),"B borsa":uk("251900 253743 253740 253713 253741 251920 251873"),"B titoli":uk("253744 253745 251714 251715 251716 251750"),"B tutti 13":uk("251900 253743 253740 253713 253741 251920 251873 253744 253745 251714 251715 251716 251750"),"B mondo":uk("251881 251882 251850") if "uk_251850" in ZF else uk("251881 251882"),"B spy5":["spy5-gy"]}
sA={n:std(ZF[l].mean(axis=1)) for n,l in AA.items()}; sB={n:-std(ZF[l].mean(axis=1)) for n,l in BB.items()}
if __name__=="__main__":
    for n,s_ in {**sA,**sB}.items(): riga(n,paniere(MH(s_,HH),{"EUR":1}))
    for a in ("A 14 fondi","A 20 fondi","A solo euro"):
        for c in ("B 5","B borsa","B titoli","B tutti 13"): riga(f"{a} + {c}",paniere(MH(std(sA[a]+sB[c].fillna(0)),HH),{"EUR":1}))
    # in dollari: flusso del gruppo sul patrimonio del gruppo
    for n,l,sg in (("A",AA["A 20 fondi"],1),("B",BB["B tutti 13"],-1)):
        z=zf(F[l].sum(axis=1),P[l].sum(axis=1)); riga(f"{n} in dollari",paniere(MH(sg*std(z),HH),{"EUR":1}))
