from base import *
print('SPY dup',S.index.duplicated().sum(),'ordine',S.index.is_monotonic_increasing,'giorni 2016-24',len(cal),'nan',int(S.loc[cal].isna().sum().sum()),'|r|>8%:',r.loc[cal][r.loc[cal].abs()>.08].round(3).to_dict())
al=pd.read_csv(Q+'nulla.csv') if False else None
import gzip,io
a=pd.read_csv(io.StringIO(gzip.decompress(open(D+'alpaca_SPY_1Day_2016-01-01_2024-12-31_all.csv.gz','rb').read()).decode()),index_col=0); a.index=pd.DatetimeIndex([x[:10] for x in a.index]); d=(a.Close.pct_change()-r.loc[cal]).abs(); print('Alpaca/Yahoo: giorni con scarto >0,1%',int((d>.001).sum()),'annuo Alpaca %.4f'%((a.Close.iloc[-1]/a.Close.iloc[0])**(252/2263)-1))
print('VIX9D: dup',v9.index.duplicated().sum(),'giorni SPY mancanti 2016-24',int(v9.reindex(cal).isna().sum()),[str(x.date()) for x in cal[v9.reindex(cal).isna()]][:10],'VIX mancanti',int(vx.reindex(cal).isna().sum()),'dal 2011 VIX9D mancanti',int(v9.reindex(S.index[S.index>='2011-01-04']).isna().sum()))
f=pd.read_csv(D+'p81_fred_VIXCLS.csv',index_col=0,parse_dates=True); f=f[f.index<=FINE].iloc[:,0]; f=pd.to_numeric(f,errors='coerce'); q=(f.reindex(cal)-vx.reindex(cal)).abs(); print('VIX Yahoo contro FRED: max scarto',q.max(),'giorni >0,05:',int((q>.05).sum()))
s1=(v9.reindex(cal)>vx.reindex(cal)); s2=(v9.reindex(cal)>f.reindex(cal)); print('segnali diversi con VIX di FRED',int((s1!=s2)[f.reindex(cal).notna()].sum()),'pareggi VIX9D=VIX',int((v9.reindex(cal)==vx.reindex(cal)).sum()))
# 20 con finestre unite invece che saltate, o con la seconda che vince
ev=sorted({cal.searchsorted(h,side='right')-1 for h in feste(cal)}); p=np.zeros(len(cal))
for E in ev:
    if E-5>=0 and E+5<len(cal): p[E-4:E+6]=1
m=mis(serie_chiusura(pd.Series(p,index=cal),2e-4),C,r); print('20 finestre unite: Sh %.3f annuo %.3f dd %.3f 2022 %.3f fuori %.2f'%(m['sh'],m['annuo'],m['dd'],m['anni'][2022],1-p.mean()))
# pagina: giorni di debito in piu
X=pd.read_csv(Q+'ser.csv',index_col=0,parse_dates=True).fillna(0); P=pd.read_csv(Q+'pos.csv',index_col=0,parse_dates=True)
gc=np.r_[1,np.diff(cal.values).astype('timedelta64[D]').astype(int)]
for k in ('20','50','56'):
    pg=(X[k]!=0).astype(float); ex=((pg-P[k])*gc).sum()*.0675/360/ (2264/252); print(k,'giorni che la pagina conta dentro in piu',int((pg>P[k]).sum()),'in meno',int((pg<P[k]).sum()),'interessi in piu l anno %.4f'%ex)
# media EPU: ultimi giorni rivisti
import glob,os
D_={}
for d in dec56()[::1]:
    e=pd.read_csv(Q+f'vint/{d.date()}.csv',index_col=0,parse_dates=True).iloc[:,0].astype(float).dropna(); c=d-pd.Timedelta(days=1)
    if e.index[-1]>=c: 
        for j in (0,1,2,3,4,7,14,28): 
            g=c-pd.Timedelta(days=j); D_.setdefault(j,[]).append(abs(np.log(e[g]/epu[g])))
print('revisione media assoluta (log) per eta del dato in giorni:',{j:(round(float(np.mean(v)),3),round(float(np.percentile(v,95)),2)) for j,v in D_.items()})
# SPY dalle due date
for i in ('2016-01-04','2016-01-08','2016-01-11'): m=mis(r.loc[cal][i:],C); print('SPY dal',i,'Sh %.4f'%m['sh'])
