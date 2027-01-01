"""Limite alto del numero di casi: senza leggere i testi (niente regole 2, 3, 4). Solo conteggi.
python3 -m stock.ricerca.prova_339.limite"""
import pandas as pd, numpy as np
from stock.ricerca.prova_339 import casi as C, scarica as S
from stock.ricerca.prova_339.tavole import tavole, DATI
dep = pd.read_parquet(DATI/"p184"/"depositi.parquet", columns=["acc","utc"]).drop_duplicates("acc").set_index("acc").utc
G = tavole(); K=G["K"]; T=G["T"]; iwm=G["iwm"]
L = pd.read_parquet(DATI/"legame_tutte.parquet"); leg={c:x for c,x in L.groupby("cik")}
def seduta(o):
    g=o.normalize(); i=K.searchsorted(g)
    return i if i<len(K) and K[i]==g and (o.hour,o.minute)<(15,30) else K.searchsorted(g,side="right")
visti=set(); R={"senza prezzo nel testo, con universo":[], "con universo e salto 5%":[]}
for c in sorted(S.colpi(), key=lambda c:c["file_date"]):
    adsh=c["id"].split(":")[0]
    if adsh in visti: continue
    visti.add(adsh)
    ora=None; sogg=[int(k) for k in c["ciks"]]
    if "13D" in c["form"]: ora,sogg=C.indice(adsh,sogg[0])
    elif adsh in dep.index: ora=pd.Timestamp(dep[adsh]).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    else: ora,_=C.indice(adsh,sogg[0])
    if ora is None: continue
    i=seduta(ora)
    if not 25<=i<len(K): continue
    for cik in sogg:
        x=leg.get(cik)
        if x is None: continue
        x=x[(x.da<=K[i-6])&(x.a>=K[i-6])&x.col.isin(T["c"].columns)]
        if len(x)==0: continue
        col=max(x.col, key=lambda k: np.nan_to_num(T["v"][k].iloc[i-25:i-5].median()))
        r6,c6,cd=T["r"][col].iloc[i-6],T["c"][col].iloc[i-6],T["c"][col].iloc[i]
        if r6>=5 and T["v"][col].iloc[i-25:i-5].median()>=1e6 and cd>0:
            g=pd.Timestamp(c["file_date"])
            R["senza prezzo nel testo, con universo"].append((cik,g))
            if (cd/c6-1)-(iwm.iloc[i]/iwm.iloc[i-6]-1)>=.05: R["con universo e salto 5%"].append((cik,g))
        break
for n,v in R.items():
    u={}; k=0
    for cik,g in v:
        if cik not in u or (g-u[cik]).days>365: u[cik]=g; k+=1
    print(n,"depositi",len(v),"casi (uno ogni 365 giorni)",k)
print("depositi distinti", len(visti))
