from conti import *
from forex.ricerca.prova_087 import ricette as ri
for n in (1,2,3):
    x=ri.calcola(n); y=x["serie"]; m=(1+y).groupby([y.index.year,y.index.month]).prod()-1; print(n,"mesi migliori",[(k,round(100*v,1)) for k,v in m.nlargest(5).items()],"peggiori",[(k,round(100*v,1)) for k,v in m.nsmallest(4).items()])
    for via in (1,2,3): k=m.nlargest(via).index; z=y.copy(); z[[ (a,b_) in set(k) for a,b_ in zip(y.index.year,y.index.month)]]=0; a=(1+z).groupby(z.index.year).prod()-1; print("  senza i",via,"mesi migliori: sharpe",round(esame.sharpe(z),2),"anni",(100*a).round(1).tolist())
    k=y.nlargest(10).index; z=y.copy(); z[k]=0; print("  senza i 10 giorni migliori",round(esame.sharpe(z),2),"| giorni migliori",[(str(i.date()),round(100*v,1)) for i,v in y.nlargest(4).items()]); mar=(y.index>="2020-02-20")&(y.index<="2020-04-10"); z=y.copy(); z[mar]=0; print("  senza 20 febbraio-10 aprile 2020: sharpe",round(esame.sharpe(z),2),"2020:",round(100*((1+z["2020"]).prod()-1),1))
    g3=(x["lordo"]-x["spese"]+x["interessi_pagati"]+x["interessi_incassati"]); print("  marzo 2020 per coppia",(100*g3.loc["2020-03"].sum()).round(1).to_dict())
