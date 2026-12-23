from base import *
import glob,os
dec=dec56(); out=[]
for d in dec:
    e=pd.read_csv(Q+f'vint/{d.date()}.csv',index_col=0,parse_dates=True).iloc[:,0].dropna(); c=d-pd.Timedelta(days=1)
    if e.index[-1]>=c: continue
    i=cal.get_loc(d)
    for j in range(1,6):
        if i+j>=len(cal): break
        g=cal[i+j]; f=Q+f'vint/{g.date()}.csv'
        if not os.path.exists(f): out.append(str(g.date())); break
        if pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0].dropna().index[-1]>=c: break
open(Q+'manc.txt','w').write('\n'.join(out)); print(len(out))
