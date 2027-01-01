import os; os.makedirs('/home/user/agentic_trading_system/stock/ricerca/dati/p320/tmp',exist_ok=True)
import pandas as pd, numpy as np
D='/home/user/agentic_trading_system/stock/ricerca/dati/'
d=pd.read_parquet(D+'p320/depositi.parquet'); k=d[d.form.isin(['8-K','8-K/A'])&d.voci.str.split(',').map(lambda v:'1.03' in v)].sort_values(['cik','utc']).copy()
k['prec']=k.groupby('cik').utc.shift(); f=k[(k.prec.isna())|(k.utc-k.prec>pd.Timedelta(days=730))].copy()
f=f[(f.utc>='2015-12-20')&(f.form=='8-K')]
f['giorno']=f.utc.dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None).dt.normalize()
L=pd.read_parquet(D+'legame_tutte.parquet')
cal=pd.read_csv(D+'alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz').ora.str[:10]; cal=pd.DatetimeIndex(pd.to_datetime(cal))
B=pd.read_parquet(D+'barre_tutte.parquet',columns=['col','data','c_r','dollari']); B=B[B.col.isin(set(L.cik.pipe(lambda s:L.col[L.cik.isin(f.cik)]))) & (B.dollari>0)]
G={c:x.set_index('data') for c,x in B.groupby('col')}
out=[];no=[]
for r in f.itertuples():
    x=L[(L.cik==r.cik)&(L.da<=r.giorno)&(L.a>=r.giorno-pd.Timedelta(days=10))]
    i=cal.searchsorted(r.giorno,side='right')
    if i+2>=len(cal): continue
    vig,ent=cal[i+1],cal[i+2]
    cand=[]
    for c in x.col.unique():
        g=G.get(c)
        if g is None: continue
        h=g.loc[:vig]
        if len(h)<1 or (vig-h.index[-1]).days>7: continue
        cand.append((float(h.dollari.tail(20).median()),c,float(h.c_r.iloc[-1]),h.index[-1]==vig,len(h.tail(20))))
    if not cand: no.append((r.cik,r.giorno,len(x))); continue
    dol,c,p,alla,n=max(cand)
    out.append((r.cik,r.giorno,r.acc,r.documento,r.utc,c,p,dol,alla,vig,ent,n))
o=pd.DataFrame(out,columns=['cik','giorno','acc','documento','utc','col','prezzo','dol','alla_vigilia','vig','ent','n20'])
o.to_parquet(D+'p320/tmp/cand.parquet'); pd.DataFrame(no,columns=['cik','giorno','righe']).to_parquet(D+'p320/tmp/senza.parquet')
p=o[(o.prezzo>=3)&(o.dol>=1e6)&o.alla_vigilia]
print('primi',len(f),'con serie',len(o),'senza',len(no),'passano',len(p)); print(p.giorno.dt.year.value_counts().sort_index().to_dict())
print('senza per anno',pd.Series([a[1].year for a in no]).value_counts().sort_index().to_dict())
print('finale Q',p.col.str.split('~').str[0].str.endswith('Q').sum())
