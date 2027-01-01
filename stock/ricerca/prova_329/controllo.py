import pandas as pd, numpy as np, glob
D="stock/ricerca/dati/p329/"
u=pd.read_parquet(D+"u1.parquet"); B=pd.read_parquet("stock/ricerca/dati/barre_tutte.parquet",columns=["col","data","o_a","c_a"])
cal=pd.to_datetime(pd.read_csv("stock/ricerca/dati/SPY.csv").Date); cal=cal[cal>="2016-01-01"].reset_index(drop=True); dopo=dict(zip(cal[:-1],cal[1:]))
c=(np.round(u.c_r*100).astype(int))%100
def scegli(m,d):
    x=u[m].assign(_d=d[m]).sort_values(["data","_d","med"],ascending=[True,True,False]); return x.groupby("data").head(20)
for nome,m,d in (("sopra",c.between(1,10),c),("sotto",c.between(90,99),100-c)):
    x=scegli(m,d); x=x.assign(e=x.data.map(dopo)).merge(B.rename(columns={"data":"e","o_a":"oo","c_a":"cc"}),on=["col","e"])
    r=x.cc/x.oo-1
    if nome=="sotto": r=r[~((x.c_a/x.ca_prima-1)<=-0.1)]
    print(nome,"lordo medio barre punti base",round(float(r.mean()*1e4),2),"mediana",round(float(r.median()*1e4),2),"oltre 30%",int((r.abs()>.3).sum()),"stesso simbolo due volte",int(x.duplicated(["e","simbolo"]).sum()),"prezzo mediano",round(float(x.c_r.median()),1))
v=pd.read_parquet(D+"u2.parquet"); M=pd.concat(map(pd.read_parquet,glob.glob(D+"minuto/*.parquet"))).rename(columns={"sim":"simbolo","g":"data"})
y=v.merge(M,on=["simbolo","data"],how="left"); y["manca"]=y.p.isna(); y["storto"]=(y.p/y.c_r-1).abs()>.2
print("V2 senza minuto per anno",y.groupby(y.data.dt.year).manca.mean().round(4).to_dict())
print("V2 storti per anno",y.groupby(y.data.dt.year).storto.mean().round(4).to_dict())
z=y[~y.manca&~y.storto&y.p.between(5,250)]; n=z.groupby("data").size(); print("V2 giorni",len(n),"minimo candidati",int(n.min()),"giorni sotto 500",int((n<500).sum()))
