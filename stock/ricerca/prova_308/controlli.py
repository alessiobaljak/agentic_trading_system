import numpy as np, pandas as pd, json
from stock.ricerca.prova_308.dati import Mercato
M=Mercato()
R=[]; pnl=[]
for x in M.eventi.itertuples():
    fine=min(x.e+126,M.ultima[x.j]); c=M.C[x.e:fine+1,x.j]; rr=M.R[x.e:fine+1,x.j]
    pnl.append(c[-1]/c[0]-1)
    a=np.diff(np.log(c)); 
    for k in np.flatnonzero(np.abs(a)>np.log(2.5)): R.append((M.simbolo[x.j],str(M.K[x.e+k+1].date()),round(float(np.exp(a[k])),2),round(float(rr[k+1]/rr[k]),2)))
R=sorted(set(R)); p=np.array(pnl)
ev=M.eventi; ret=pd.Series(p); 
print('salti oltre 2,5 volte in tenuta',len(R)); print(R[:40])
print('titolo in 126 sedute: medio',round(p.mean(),3),'mediano',round(float(np.median(p)),3),'oltre +100%',int((p>1).sum()),'massimo',round(float(p.max()),1))
im=M.iwm; iw=np.array([im[min(x.e+126,M.ultima[x.j])]/im[x.e]-1 for x in ev.itertuples()]); print('IWM negli stessi giorni medio',round(iw.mean(),3))
y=pd.DataFrame({'a':M.K[ev.e].year,'t':p,'i':iw}); print(y.groupby('a').agg(n=('t','size'),titolo=('t','mean'),iwm=('i','mean')).round(3).T.to_string())
print('oggi non facili',int(M.difficile[ev.j].sum()),'su',len(ev))
