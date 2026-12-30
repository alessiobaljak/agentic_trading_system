import sys; sys.dont_write_bytecode=True
sys.path[:0]=['/home/user/agentic_trading_system/stock/revisioni/repro_prova224','/home/user/agentic_trading_system']
from mio import *
cal,P=prezzi(); H,f20=posizioni(cal,P)
from stock.insieme import calcolo_224 as K0
D=K0.carica(); i0=D['i0']
print('calendario uguale',cal.equals(D['cal']), {s:int(P[s].Close.iloc[i0-300:].isna().sum()) for s in ST})
for k in UNDICI:
    a=abs(H[k][0]-D['H'][k][0])[i0-70:]; b=abs(H[k][1]-D['H'][k][1])[i0-70:]
    d=np.flatnonzero((a.max(1)>1e-6)|(b.max(1)>1e-6)); print(k,'scarto max %.1e %.1e'%(a.max(),b.max()),'giorni diversi',len(d), [str(cal[i0-70+x].date()) for x in d[:4]])
C=Conto(cal,P); idx=cal[C.i0:]; c=pd.Series(C.c,index=cal)[idx]; spy=P['SPY'].AC.pct_change()[idx]
X=pd.read_csv('/home/user/agentic_trading_system/stock/insieme/risultati_224/serie.csv.gz',index_col=0,parse_dates=True)
for n,q in (('A',QA),('U',QU)):
    N,G=quote(q)(H); m=C.molt(N,G); x,r=C.gira(N,G,m); print(n,{a:round(b,4) for a,b in mis(x,c).items()},'scarto max dalla serie salvata %.1e corr %.6f'%(abs(x-X[n]).max(),x.corr(X[n]))); print('   ',{a:round(b,3) for a,b in r.items()})
    print('   anni',{a:round(float((1+g).prod()-1)*100,1) for a,g in x.groupby(x.index.year)})
x,r=C.gira(*H['VIX'],tetto=None); print('VIX',mis(x,c),abs(x-X.migliore).max()); print('SPY',mis(spy,c),abs(spy-X.SPY).max())
print({a:round(float((1+g).prod()-1)*100,1) for a,g in x.groupby(x.index.year)}); print({a:round(float((1+g).prod()-1)*100,1) for a,g in spy.groupby(spy.index.year)})
