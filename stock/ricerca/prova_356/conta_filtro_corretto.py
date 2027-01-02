"""Prova 356: conteggio dei casi con il filtro corretto il 2 gennaio 2027 (REGOLE.md, «Correzione»). Nessun rendimento."""
import sys, re; sys.path.insert(0,"/home/user/agentic_trading_system")
import pandas as pd
from stock.ricerca.prova_356 import casi as C, scarico as S
c,_,L,m=C.costruisci()
MESI="january february march april may june july august september october november december".split()
DATA=re.compile(r"(?:sales|distribution) agreement[^.]{0,250}?dated\s+(?:as of\s+)?("+"|".join(MESI)+r")\s+(\d{1,2}),?\s+(\d{4})", re.I)
def leggi(f):
    t=re.sub(r"\s+"," ",L[f]["testo"][:8000]).lower()
    a=bool(re.search(r"at[- ]the[- ]market",t)) and bool(re.search(r"(sales|distribution) agreement",t))
    b="underwriting discount" in t or "public offering price" in t
    x=DATA.search(t); d=pd.Timestamp(int(x[3]),MESI.index(x[1].lower())+1,min(int(x[2]),28)) if x else None
    return a,b,d
R=c.file.map(leggi); c["cop"]=[r[0] for r in R]; c["sott"]=[r[1] for r in R]; c["acc_data"]=pd.to_datetime([r[2] for r in R]); c["eta"]=(c.data-c.acc_data).dt.days
print("copertina",c.cop.sum(),"sottoscrittori",c.sott.sum(),"senza data",c.acc_data.isna().sum(),"eta' >90",(c.eta>90).sum())
ok=c[c.cop&~c.sott&~(c.eta>90)]; print(len(ok),ok.data.dt.year.value_counts().sort_index().to_dict(),"senza data fra i buoni",ok.acc_data.isna().sum())
v=set(c.sample(20,random_state=356).file)
for r in c[c.file.isin(v)].sort_values("data").itertuples(): print(r.simbolo,r.data.date(),r.cop,r.sott,r.eta, "TENUTO" if r.file in set(ok.file) else "-")
