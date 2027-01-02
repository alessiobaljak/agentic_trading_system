import sys; sys.path.insert(0,"/home/user/agentic_trading_system/stock/revisioni/repro_prova350")
import base as b, pandas as pd, numpy as np, glob
pd.set_option("display.width",220,"display.max_columns",30)
t=b.titoli(); z=t[t.P1<5]; print(len(z), z.groupby([z.g.dt.year,"lato"]).size().unstack().to_string()); print(z.P1.describe().round(2).to_dict()); print(z[["g","sim","lato","P1","ch","y"]].sample(12,random_state=1).to_string())
g=sorted(glob.glob(str(b.DATI/"grezze1500"/"*"))); print(len(g), g[:2])
import pyarrow.parquet as pq
print(pq.ParquetFile(g[0]).schema_arrow.names)
R=[]
for f in g:
    d=pd.read_parquet(f, filters=[("simbolo","in",["OVV","EXE","MTDR","CTRA"])]); R.append(d)
R=pd.concat(R); R["ora"]=pd.to_datetime(R.ora); print(R[(R.simbolo=="OVV")&(R.ora>="2020-03-04")&(R.ora<="2020-03-13")].to_string())
m=b.somma_v0(pd.DatetimeIndex(sorted(t.g.unique())))[0]
# confronto Craw con ch d'asta per tutte le posizioni
G=[]
S=set(t.sim)
for f in g:
    d=pd.read_parquet(f, columns=["simbolo","ora","Craw"]); G.append(d[d.simbolo.isin(S)])
G=pd.concat(G); G["g"]=pd.to_datetime(G.ora).dt.normalize(); G=G.drop_duplicates(["simbolo","g"],keep="last")
w=t.merge(G[["simbolo","g","Craw"]],left_on=["sim","g"],right_on=["simbolo","g"],how="left"); print("posizioni con Craw", w.Craw.notna().mean(), "Craw lontano da ch oltre 5%", ((w.Craw/w.ch-1).abs()>.05).sum()); q=w[(w.Craw/w.ch-1).abs()>.05]; print(q[["g","sim","lato","P1","ch","Craw","y"]].head(15).to_string()); print((w.P1<5).sum(), ((w.P1<5)&(w.Craw>=5)).sum(), ((w.P1<5)&w.Craw.isna()).sum())
w.to_parquet(b.TMP/"titoli_craw.parquet")
