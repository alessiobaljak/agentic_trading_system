import sys; sys.dont_write_bytecode=True
sys.path[:0]=['/home/user/agentic_trading_system/stock/revisioni/repro_prova224']
from mio import *
cal,P=prezzi(); imp={'2004-06-11','2007-01-02','2012-10-29','2012-10-30'}
ok=cal[cal<='2015-12-31']; P1={s:d.loc[ok] for s,d in P.items()}; H1,_=posizioni(ok,P1,epu_pesi=pd.Series({ok[-1]:0.0}),inizio='2008-03-03',impreviste=imp); K=Conto(ok,P1,da='2008-06-02')
i1=ok[K.i0:]; c1=pd.Series(K.c,index=ok)[i1]; s1=P1['SPY'].AC.pct_change()[i1]
fondo=['60','61','96','153','VIX']; A={**{k:1/5 for k in fondo},**{k:1/3 for k in ('20','35','88')}}; U={k:1/8 for k in fondo+['20','35','88']}
f=lambda x:{a:round(float(v),3) for a,v in mis(x,c1).items()}
for k in fondo+['20','35','88']: print(k,f(K.gira(*H1[k],tetto=None)[0]))
for n,q in (('A',A),('U',U)):
    N,G=quote(q)(H1); m=K.molt(N,G); x,r=K.gira(N,G,m); print(n,f(x),'m medio %.2f max %.2f'%(m[K.i0:].mean(),m[K.i0:].max()),'lorda media %.2f'%r['ln_media']); print(n,'m=1',f(K.gira(N,G)[0]))
    y=pd.Series(m,index=ok)['2008-06':'2009-06'].resample('ME').last().round(2).to_dict(); print({str(a)[:7]:b for a,b in y.items()})
    print('per anno',{a:round(float((1+g).prod()-1)*100,1) for a,g in x.groupby(x.index.year)})
print('SPY',{a:round(float((1+g).prod()-1)*100,1) for a,g in s1.groupby(s1.index.year)})
C=Conto(cal,P); H,_=posizioni(cal,P); N,G=quote(QA)(H); m=C.molt(N,G); y=pd.Series(m,index=cal)['2016-05':].resample('ME').last(); print('2016-2024 m sopra 1,2:',{str(a)[:7]:round(b,2) for a,b in y[y>1.2].items()})
