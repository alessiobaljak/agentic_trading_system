"""Quante delle società del legame assenti da depositi.parquet hanno davvero depositato 8-K nel 2016-2024 (indice trimestrale della SEC)."""
import gzip, time, collections, sys
import pandas as pd, requests
B="/home/user/agentic_trading_system/stock/ricerca/dati/"
d=pd.read_parquet(B+"p184/depositi.parquet",columns=["cik","form"]); L=pd.read_parquet(B+"legame_tutte.parquet")
print(d.form.value_counts().head(6).to_dict())
m=set(L.cik.dropna().astype(int))-set(d.cik)
c=collections.Counter(); altri=collections.Counter()
for a in range(2016,2025):
    for q in range(1,5):
        u=f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/master.gz"
        for k in range(4):
            r=requests.get(u,headers={"User-Agent":"ricerca-azioni contatto@example.com"},timeout=60)
            if r.status_code==200: break
            time.sleep(20)
        else: sys.exit(f"{u} {r.status_code}")
        for l in gzip.decompress(r.content).decode("latin-1").splitlines():
            p=l.split("|")
            if len(p)==5 and p[0].isdigit() and int(p[0]) in m:
                (c if p[2] in("8-K","8-K/A") else altri)[int(p[0]) if p[2] in("8-K","8-K/A") else p[2]]+=1
        time.sleep(4)
print("mancanti",len(m),"con 8-K",len(c),"comunicati",sum(c.values())); print(altri.most_common(8)); print(c.most_common(15))
pd.Series(c,name="n").rename_axis("cik").to_csv(B+"p352/tmp/mancanti902.csv")
