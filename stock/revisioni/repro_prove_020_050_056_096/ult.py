from base import *
import os
X=pd.read_csv(Q+'ser.csv',index_col=0,parse_dates=True); X.columns=[20,50,56,96]; rr=r.loc[cal]; X['mix']=X.fillna(0)[[20,50,56,96]].mean(axis=1)
def alfa(x):
    x=x.dropna(); y=(x-C.reindex(x.index)); z=(rr-C).reindex(x.index); A=np.c_[np.ones(len(z)),z]; b=np.linalg.lstsq(A,y,rcond=None)[0]; e=y-A@b; g=A*e.to_numpy()[:,None]; M=g.T@g
    for k in range(1,21): w=1-k/21; q=g[k:].T@g[:-k]; M=M+w*(q+q.T)
    i=np.linalg.inv(A.T@A); V=i@M@i; return b[0]*252*100,b[0]/V[0,0]**.5,b[1]
for k in X:
    a=alfa(X[k]); l=alfa(X[k]['2021':]); q=(X.index<'2020-02-15')|(X.index>'2020-04-30'); s=alfa(X[k][q]); print(k,'alfa %.1f punti l anno, t %.2f, beta %.2f | 2021-24 %.1f t %.2f | senza feb-apr 2020 %.1f t %.2f'%(a+l[:2]+s[:2]))
# 56 con valori di allora a leva 2
import re,types
src=open(Q+'leva.py').read().split("dop=lambda")[0]; exec(src)
A=pd.read_csv(Q+'vero56.csv',index_col=0,parse_dates=True); w=pd.Series(np.nan,index=cal)
for d,v in A.dz_vero.astype(float).items(): w[d]=0. if v>1 else 1.
w=w.ffill().fillna(0).to_numpy()
for L in (1.,2.):
    m=f(conto(w,L,1e-4))[1]; print('56 valori di allora leva',L,'annuo %.4f dd %.4f Sh %.3f'%(m['annuo'],m['dd'],m['sh']))
