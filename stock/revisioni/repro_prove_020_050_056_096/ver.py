from base import *
import glob
f=lambda a,b:float((1+r.loc[a:b]).prod()-1)
print('SPY 9-13/3/2020 %.4f'%f('2020-03-09','2020-03-13'),'4-7/1/2016 %.4f'%f('2016-01-04','2016-01-07'),'4-8/1/2016 %.4f'%f('2016-01-04','2016-01-08'))
g=pd.read_csv(Q+'vint/2024-07-12.csv',index_col=0,parse_dates=True).iloc[:,0]; print('2024-07-05 nella versione del 12/7:',g.get(pd.Timestamp('2024-07-05')))
g=pd.read_csv(Q+'vint/2024-12-20.csv',index_col=0,parse_dates=True).iloc[:,0]; print('nella versione del 20/12/2024: 9/1/24',g[pd.Timestamp('2024-01-09')],' 5/7/24',g[pd.Timestamp('2024-07-05')])
n={}
for h in sorted(glob.glob(Q+'vint/*.csv')):
    e=pd.read_csv(h,index_col=0,parse_dates=True).iloc[:,0].dropna().tail(8); m=int((e<12).sum()); 
    if m>=1: n[h[-14:-4]]=m
print('versioni con segnaposto sotto 12 negli ultimi 8 giorni',len(n),n)
