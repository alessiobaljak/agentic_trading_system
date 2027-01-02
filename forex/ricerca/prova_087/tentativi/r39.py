# controlli: frazionamenti, niente futuro, prezzo al posto del flusso, segnali spostati
from conti import *
from forex.ricerca.prova_087 import ricette as ri, flussi as fl
from r33 import val
tutti=sorted(set(s.EUROPA+s.AMERICA+sum((s.PROPRI[v] for v in ri.INCROCI_EURO.values()),[])+ri.CINA))
print(len(tutti),"fondi"); n=0
for f in tutti:
    d=fl.fondo(f); q=d.quote.ffill().pct_change(); v=d.nav.ffill().pct_change(); k=(q.abs()>.25)&(v.abs()>.18); n+=k.sum()
    if k.any(): print(f,[(str(i.date()),round(q[i],2),round(v[i],2)) for i in d.index[k]][:4])
    gr=(q.abs()>.34)["2016":].sum()
    if gr>3: print("   salti di oltre un terzo 2016-20",f,int(gr))
# niente futuro: taglio i flussi a una data e confronto le quote volute fino a li'
W=ri.quote(.25,.26,.13,.10); orig=fl.fondo
for taglio in ("2017-03-10","2018-09-28","2020-03-16"):
    t=pd.Timestamp(taglio); fl.fondo=lambda n,_t=t: orig(n)[:_t]
    s.giorni_di_borsa.cache_clear()
    w2=ri.quote(.25,.26,.13,.10); lim=b.noto_dal([t])[0]; d=(W[:lim]-w2[:lim]).abs().max().max(); print("taglio",taglio,"differenza massima fino al",lim.date(),f"{d:.2e}","| dopo:",round((W[lim:]-w2[lim:]).abs().max().max(),2))
fl.fondo=orig; s.giorni_di_borsa.cache_clear()
