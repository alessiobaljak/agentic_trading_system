from base import *
import base
t=pd.read_csv(Q+'dtb3_old.csv'); t.columns=['d','t']; t.index=pd.to_datetime(t.d); t=pd.to_numeric(t.t,errors='coerce').dropna()
ix=S.index[(S.index>='1993-02-01')&(S.index<='2015-12-31')]
c=(t.reindex(t.index.union(ix)).ffill().shift(1).reindex(ix)/100/252).fillna(0)
def riga(n,x,cc=c):
    x=x.dropna(); m=mis(x,cc,r); print('  %-40s n %d annuo %5.2f%% (SPY %5.2f%%) dd %5.1f%% (%.1f%%) Sh %.3f (SPY %.3f) t %.2f'%(n,m['n'],m['annuo']*100,m['spy_annuo']*100,m['dd']*100,m['spy_dd']*100,m['sh'],m['sh_spy'],m['t_tetto'])); return m
nonprev=pd.to_datetime(['1994-04-27','2001-09-11','2001-09-12','2001-09-13','2001-09-14','2004-06-11','2007-01-02','2012-10-29','2012-10-30'])
h=[x for x in feste(ix) if x not in nonprev]; print('feste',len(h),'l anno',round(len(h)/22.9,2)); ev=sorted({ix.searchsorted(x,side='right')-1 for x in h})
def ser(p,lato,fc=False):
    x=p*r.reindex(p.index); dv=(p.shift(-1)-p).fillna(0); x=x-lato*dv.abs()-SEC*(-dv).clip(lower=0)
    return x+(1-p)*c.reindex(p.index) if fc else x
print('== 20, 1993-2015')
p=pos20(ix,ev=ev); riga('-5 +5',ser(p,2e-4)); riga('-5 +5 con contanti fuori',ser(p,2e-4,True))
for a,b in (('1993','1999'),('2000','2009'),('2010','2015')): riga(f'  {a}-{b}',ser(p,2e-4)[a:b])
for a,b in ((-4,5),(-6,5),(-5,4),(-5,6),(-5,0),(0,5),(-2,0),(-1,0)): riga(f'{a} {b}',ser(pos20(ix,a,b,ev=ev),2e-4))
# rendimento medio al giorno dentro contro fuori
for nome,iy,pp in (('1993-2015',ix,p),('2016-2024',cal,pos20(cal))):
    a=r.loc[iy][pp==1]; b=r.loc[iy][pp==0]; print('  ',nome,'media giorno dentro %.2f pb (n %d, vol %.1f%%), fuori %.2f pb (n %d, vol %.1f%%), t diff %.2f'%(a.mean()*1e4,len(a),a.std()*252**.5*100,b.mean()*1e4,len(b),b.std()*252**.5*100,(a.mean()-b.mean())/np.sqrt(a.var()/len(a)+b.var()/len(b))))
print('== 96, 1998-2015')
V=vol.to_numpy(); per=S.index.to_period('M')
def p96(off=0,q=80,W=1000,da='1997-12-01',ogni=False):
    cur=1.; p=np.zeros(len(S)); seg={}
    I=[i for i in range(len(S)-1) if S.index[i]>=pd.Timestamp(da) and (ogni or per[i+1]!=per[i])]
    for i in I:
        j=i-off; s=np.percentile(V[j-W:j],q); a,b=V[j-1]>s,V[j]>s
        if a==b: cur=0. if b else 1.
        seg[j]=cur
    cur=1.
    for t_ in range(len(S)):
        if t_-1 in seg: cur=seg[t_-1]
        p[t_]=cur
    return pd.Series(p,index=S.index)
def s96(p,cc,a,b):
    pv=p.shift(1).fillna(0); ca=cc.reindex(p.index).fillna(0); x=pv*notte+p*giorno+(1-(p+pv)/2)*ca-(p-pv).abs()*6e-4
    return x[(x.index>=a)&(x.index<=b)]
m=riga('V4 1998-2015',s96(p96(),c,'1998-01-02','2015-12-31'))
for a,b in (('1998','2002'),('2003','2009'),('2010','2015')): riga(f'  {a}-{b}',s96(p96(),c,a+'-01-01',b+'-12-31'))
o=[mis(s96(p96(off=k),c,'1998-01-02','2015-12-31'),c)['sh'] for k in range(21)]; print('  per giorno della decisione',np.round(o,2),'media',np.mean(o).round(3))
riga('decisa ogni giorno',s96(p96(ogni=True),c,'1998-01-02','2015-12-31'))
print('== 96 2016-2024 altre forme')
o={k:mis(s96(p96(off=k,da='2015-10-01'),C,'2016-01-04','2024-12-31'),C)['sh'] for k in range(21)}; print('  per giorno',{k:round(v,2) for k,v in o.items()},'media',round(np.mean(list(o.values())),3))
z=pd.concat([s96(p96(off=k,da='2015-10-01'),C,'2016-01-04','2024-12-31') for k in range(21)],axis=1).mean(axis=1); riga('21 quote scaglionate',z,C)
x=s96(p96(ogni=True,da='2015-10-01'),C,'2016-01-04','2024-12-31'); riga('decisa ogni giorno',x,C)
print('== 50 2011-2015 gia fatto')
print('== 56, 1996-2015 con indice di oggi')
e=pd.read_csv(Q+'epu_old.csv',index_col=0,parse_dates=True).iloc[:,0].astype(float).asfreq('D'); print('  vuoti',int(e.isna().sum()),'<=0',int((e<=0).sum())); e=e.interpolate()
iy=ix[ix>='1993-02-01']; dec=[]
for f in pd.date_range('1993-02-05','2015-12-31',freq='W-FRI'):
    d=iy[iy.searchsorted(f,side='right')-1]
    if not dec or d!=dec[-1]: dec.append(d)
sg={d:dz(e,d-pd.Timedelta(days=1)) for d in dec}
def pp(k): 
    p=pd.Series(np.nan,index=iy)
    for d,v in sg.items():
        i=iy.get_loc(d)+1
        if i<len(iy): p.iloc[i]=0. if v>k else 1.
    return p.ffill()
p=pp(1.); x=ser(p.fillna(0),1e-4)[p.notna()]; riga('V4 1993-2015',x); 
for a,b in (('1993','1999'),('2000','2009'),('2010','2015')): riga(f'  {a}-{b}',x[a:b])
print('  fuori',round(1-p.mean(),3))
