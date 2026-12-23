from base import *
a=pd.read_csv(D+'alpaca_SPY_1Day_2016-01-01_2024-12-31_all.csv.gz',index_col=0,compression='infer') if False else None
import gzip,io,zipfile,tarfile
raw=open(D+'alpaca_SPY_1Day_2016-01-01_2024-12-31_all.csv.gz','rb').read()
t=gzip.decompress(raw).decode(); a=pd.read_csv(io.StringIO(t),index_col=0); a.index=pd.DatetimeIndex([x[:10] for x in a.index]); a=a[a.index<=FINE]
ra=a['Close'].pct_change(); assert (a.index==cal).all()
y=pd.read_csv(R+'prova_020/risultati/serie_nette.csv.gz',index_col=0,parse_dates=True)['CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo']
p=pos20(cal); x=serie_chiusura(p,0.0002,rr=ra)
d=(x-y).abs(); print('20 con Alpaca: scarto max %.2e'%d.max(), 'corr',np.corrcoef(x,y)[0,1])
# quote fisse: il motore compra 1/P quote del capitale 1 -> non composto dentro la finestra
f,_=finestre20(cal); q=pd.Series(0.,index=cal); cl=a['Close']; z=pd.Series(0.,index=cal)
for e,u in f:
    n=1/cl.iloc[e]; 
    for i in range(e+1,u+1): z.iloc[i]+=n*(cl.iloc[i]-cl.iloc[i-1])
    z.iloc[e]-=0.0002; z.iloc[u]-=(0.0002+SEC)*cl.iloc[u]*n
print('20 quote fisse sul capitale 1: scarto max %.2e'%(z-y).abs().max(), mis(y,C)['sh'],mis(z,C)['sh'])
v=pd.to_datetime(['2016-01-04']); print(cal[:3])
# feste non previste
print([str(h.date()) for h in feste(cal) if h in pd.to_datetime(['2018-12-05'])], [ (str(cal[e].date()),str(cal[u].date())) for e,u in f if cal[e]>=pd.Timestamp('2018-11-01') and cal[e]<=pd.Timestamp('2019-01-20')])
