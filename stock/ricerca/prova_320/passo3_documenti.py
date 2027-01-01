import pandas as pd, numpy as np, gzip, re, html, time, requests, sys
sys.path.insert(0,'/home/user/agentic_trading_system')
D='/home/user/agentic_trading_system/stock/ricerca/dati/'
from stock.ricerca.prova_320.buchi import chiedi
o=pd.read_parquet(D+'p320/tmp/cand2.parquet')
cal=pd.read_csv(D+'alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz').ora.str[:10]; cal=pd.DatetimeIndex(pd.to_datetime(cal))
B=pd.concat([pd.read_parquet(D+'barre_tutte.parquet',filters=[('col','in',list(set(o.col)))]),pd.read_parquet(D+'p320/buchi.parquet')[['col','simbolo','data','o_a','c_a','c_r','dollari']]])
B=B[B.dollari>0].drop_duplicates(['col','data']).sort_values(['col','data'])
G={c:x.set_index('data') for c,x in B.groupby('col')}
sel=[]
for r in o.itertuples():
    h=G[r.col]; i=cal.searchsorted(r.giorno,side='right')
    for k in range(6):
        if i+2+k>=len(cal): break
        p=h.loc[:cal[i+1+k]].tail(20)
        if len(p)==20 and p.c_r.iloc[-1]>=3 and p.dollari.median()>=1e6 and cal[i+2+k] in h.index: sel.append(r.Index); break
s=o.loc[sel].sort_values('giorno').reset_index(drop=True)
s.to_parquet(D+'p320/sel.parquet')
B[B.col.isin(set(s.col))].to_parquet(D+'p320/serie_eventi.parquet',index=False)
# documenti (SEC: una richiesta ogni 3 secondi) e minimi (Alpaca)
import os
os.makedirs(D+'p320/testi',exist_ok=True)
for r in s.itertuples():
    f=D+f'p320/testi/{r.acc}.txt.gz'
    if not os.path.exists(f):
        time.sleep(3.1)
        u=f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{r.acc.replace('-','')}/{r.documento}"
        x=requests.get(u,headers={'User-Agent':'ricerca-azioni contatto@example.com'},timeout=60); x.raise_for_status()
        t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',x.text)))
        gzip.open(f,'wt').write(t)
M=[]
for r in s.itertuples():
    sim=r.col.split('~')[0]; tok=None
    da=r.giorno-pd.Timedelta(days=5); a=min(r.giorno+pd.Timedelta(days=160),pd.Timestamp('2024-12-31'))
    j=chiedi(dict(symbols=sim,timeframe='1Day',start=str(da.date()),end=str(a.date()),limit=10000,adjustment='raw',feed='sip',asof=str(r.giorno.date())))
    for b in (j.get('bars') or {}).get(sim,[]): M.append((r.col,b['t'][:10],b['l'],b['c']))
pd.DataFrame(M,columns=['col','data','l','c']).drop_duplicates(['col','data']).to_parquet(D+'p320/minimi.parquet',index=False)
print('selezionati',len(s),'con minimi',len({m[0] for m in M}))
for r in s.itertuples(): print(r.Index,r.giorno.date(),r.col,round(r.prezzo,2))
