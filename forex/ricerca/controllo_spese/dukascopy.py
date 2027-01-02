"""Differenza fra acquisto e vendita di Dukascopy (scambi veri, copia pubblica vessel888/dukascopy-ticks su Hugging Face), di FXCM e della nostra tabella, negli stessi minuti, ore 3-15 di New York.
Uso: PYTHONPATH=. python3 forex/ricerca/controllo_spese/dukascopy.py"""
import subprocess, os, json
import pandas as pd, numpy as np
from forex.ricerca import spese
T = "forex/ricerca/dati/seconda/tmp/"
B="https://huggingface.co/datasets/vessel888/dukascopy-ticks/resolve/main/data/"
for c in ("AUDUSD","EURUSD","GBPUSD","USDCHF","USDJPY"):
    L=json.loads(subprocess.run(["curl","-s","--max-time","30",f"https://huggingface.co/api/datasets/vessel888/dukascopy-ticks/tree/main/data/{c}?limit=1000"],capture_output=True,text=True).stdout)
    if isinstance(L,dict): print(c,L); continue
    for m in ("2018-08","2023-04"):
        f=[x["path"].split("/")[-1] for x in L if x["path"].split("/")[-1][:7]==m]
        if not f: print(c,m,"no"); continue
        q=T+f"duka_{c}_{m}.parquet"
        if not os.path.exists(q): r=subprocess.run(["curl","-sL","-f","--max-time","90","-o",q,f"{B}{c}/{f[0]}"]); 
        if not os.path.exists(q): print(c,m,"rifiutato"); continue
        d=pd.read_parquet(q); t=pd.to_datetime(d.timestamp,unit="ms"); s=pd.Series(((d.askPrice-d.bidPrice)/d.bidPrice).to_numpy(),index=t); s=s.groupby(s.index.floor("min")).last()
        ny=s.index.tz_localize("UTC").tz_convert("America/New_York"); k=(ny.dayofweek<5)&(ny.hour>=3)&(ny.hour<15); x=s[k]; n=spese.differenza(c,x.index)-spese.RICARICO
        g=[]
        for w in sorted({(i.isocalendar()[0],i.isocalendar()[1]) for i in x.index.normalize().unique()}):
            z=T+f"w_{c}_{w[0]}_{w[1]}.gz"
            if not os.path.exists(z): subprocess.run(["curl","-s","-f","--max-time","50","-o",z,f"https://candledata.fxcorporate.com/m1/{c}/{w[0]}/{w[1]}.csv.gz"])
            if os.path.exists(z): g.append(pd.read_csv(z))
        h=pd.concat(g); h.index=pd.to_datetime(h.DateTime,format="%m/%d/%Y %H:%M:%S.%f"); h=h[~h.index.duplicated()]; i=x.index.intersection(h.index); fx=((h.AskClose-h.BidClose)/h.BidClose).loc[i]
        print(c,m,f"dukascopy media {x.mean()*1e4:.2f} mediana {x.median()*1e4:.2f} | fxcm media {fx.mean()*1e4:.2f} mediana {fx.median()*1e4:.2f} | nostra {np.mean(n)*1e4:.2f}",flush=True)
