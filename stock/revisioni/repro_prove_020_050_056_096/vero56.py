from base import *
import os
dec=dec56(); fin=pd.read_csv(Q+'dz4.csv',index_col=0,parse_dates=True).iloc[:,0]; A={}
for d in dec:
    f=Q+f'vint/{d.date()}.csv'
    if not os.path.exists(f): continue
    e=pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0].astype(float).dropna().asfreq('D'); bu=int(e.isna().sum()); e=e.interpolate(); e[e<=0]=np.nan; e=e.interpolate()
    c=d-pd.Timedelta(days=1); u=e.index[-1]; cc=min(c,u)
    A[d]=dict(ultimo=u,ritardo=(d-u).days,vuoti=bu,dz_oggi=fin[d],dz_vero=dz(e,cc),z=zz(e,cc))
A=pd.DataFrame(A).T; A.to_csv(Q+'vero56.csv'); a=A.dz_vero.astype(float); b=A.dz_oggi.astype(float)
print(len(A),'corr %.3f'%a.corr(b),'scarto medio %.2f'%(a-b).abs().mean(),'nan',int(a.isna().sum()),'segnali fuori: indice di oggi',int((b>1).sum()),'indice di allora',int((a>1).sum()),'tutti e due',int(((a>1)&(b>1)).sum()))
print(pd.crosstab(A.index.year,A.ritardo).to_string())
print(A[(a>1)!=(b>1)][['ultimo','dz_oggi','dz_vero']].to_string())
