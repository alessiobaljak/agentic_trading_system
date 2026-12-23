from base import *
P=pd.read_csv(Q+'pos.csv',index_col=0,parse_dates=True); rr=r.loc[cal]
for k in ('50','56','96'):
    p=P[k].to_numpy(); b=np.flatnonzero(np.diff(np.r_[1,p,1])); ep=[(b[i],b[i+1]) for i in range(0,len(b),2)] if p[0]==0 or True else []
    ep=[(a,z) for a,z in ep if a<len(p) and p[a]==0]; v=pd.Series({str(cal[a].date())+' '+str(z-a):float((1+rr.iloc[a:z]).prod()-1) for a,z in ep})
    print(k,'episodi fuori',len(v),'SPY negativo durante: %d (%.0f%%)'%((v<0).sum(),(v<0).mean()*100),'somma log evitata %.3f'%(-np.log1p(v).sum()),'media %.2f%%'%(v.mean()*100),'senza i 2 migliori %.3f'%(-np.log1p(v.sort_values()[2:]).sum())); print('   peggiori',v.nsmallest(4).round(3).to_dict(),'migliori',v.nlargest(4).round(3).to_dict())
V=vol.to_numpy(); per=S.index.to_period('M')
def p96(off):
    cur=1.; p=np.zeros(len(S)); seg={}
    for i in [i for i in range(len(S)-1) if S.index[i]>=pd.Timestamp('2015-10-01') and per[i+1]!=per[i]]:
        j=i-off; s=np.percentile(V[j-1000:j],80); a,b=V[j-1]>s,V[j]>s
        if a==b: cur=0. if b else 1.
        seg[j]=cur
    cur=1.
    for t in range(len(S)):
        if t-1 in seg: cur=seg[t-1]
        p[t]=cur
    return pd.Series(p,index=S.index).loc[cal]
f=lambda z:z.mean()/z.std()*252**.5
k=(cal<'2020-02-15')|(cal>'2020-04-30'); o={};q={};dd_={}
for off in range(21):
    x=serie96(p96(off)); o[off]=f((x-C)[k]); q[off]=mis(x,C); 
print('96 senza feb-apr 2020, per giorno:',{a:round(b,2) for a,b in o.items()},'media %.2f'%np.mean(list(o.values())),'SPY %.2f'%f((rr-C)[k]))
print('annuo',{a:round(m['annuo']*100,1) for a,m in q.items()},'sopra SPY 0,734:',sum(m['sh']>.7343 for m in q.values()),'discese',{a:round(m['dd']*100) for a,m in q.items()})
