from base import *
P=pd.read_csv(Q+'pos.csv',index_col=0,parse_dates=True); X=pd.read_csv(Q+'ser.csv',index_col=0,parse_dates=True).fillna(0); X.columns=P.columns=[20,50,56,96]
rr=r.loc[cal]; f=lambda x:(1+x).prod()-1
print('== concentrazione (contributo alla differenza con lo SPY e al guadagno)')
for k in X:
    x=X[k]; tot=np.log1p(x).sum(); g=np.sort(np.log1p(x))[::-1]; m=np.log1p(x).groupby([x.index.year,x.index.month]).sum().sort_values(ascending=False)
    att=np.log1p(x)-np.log1p(rr); 
    # Sharpe oltre contanti senza i 5 giorni migliori della strategia; differenza di Sharpe senza i 5 giorni che piu aiutano contro lo SPY
    z=x-C; zs=rr-C; s=lambda a:a.mean()/a.std()*252**.5
    b=x.nlargest(5).index; ev=(x-rr).nlargest(5).index; ev10=(x-rr).nlargest(10).index
    print(k,'log tot %.3f; 5 giorni migliori %.0f%%, 3 mesi migliori %.0f%%'%(tot,g[:5].sum()/tot*100,m[:3].sum()/tot*100),'| Sh senza 5 migliori %.2f'%s(z.drop(b)),'| senza i 5 giorni evitati migliori: Sh %.2f contro SPY %.2f'%(s(z.drop(ev)),s(zs.drop(ev))),[str(d.date()) for d in ev],'| senza 10: %.2f contro %.2f'%(s(z.drop(ev10)),s(zs.drop(ev10))))
    print('    togliendo un anno (Sh strategia - SPY):',{a:round(s(z[z.index.year!=a])-s(zs[zs.index.year!=a]),2) for a in range(2016,2025)},' senza feb-apr 2020: %.2f contro %.2f'%(s(z[(z.index<'2020-02-15')|(z.index>'2020-04-30')]),s(zs[(zs.index<'2020-02-15')|(zs.index>'2020-04-30')])))
    print('    2016-2020: %.2f (SPY %.2f)  2021-2024: %.2f (SPY %.2f)'%(s(z[:'2020']),s(zs[:'2020']),s(z['2021':]),s(zs['2021':])))
print('== clima: rialzo (SPY a 126 giorni >+5%), ribasso (<-5%), laterale')
t=S['Adj Close'].pct_change(126).shift(1).loc[cal]; cl=np.where(t>.05,'rialzo',np.where(t<-.05,'ribasso','laterale'))
print(pd.DataFrame({**{k:X[k].groupby(cl).mean()*252*100 for k in X},'SPY':rr.groupby(cl).mean()*252*100,'giorni':pd.Series(1,index=cal).groupby(cl).sum()}).round(1).to_string())
print('== somiglianza'); print('dentro',P.mean().round(3).to_dict()); print('giorni con la stessa posizione'); print(pd.DataFrame({a:{b:(P[a]==P[b]).mean() for b in P} for a in P}).round(2).to_string())
print('attesi se slegate'); m=P.mean(); print(pd.DataFrame({a:{b:m[a]*m[b]+(1-m[a])*(1-m[b]) for b in P} for a in P}).round(2).to_string())
print('correlazione posizioni'); print(P.corr().round(2).to_string()); print('corr rendimenti'); print(X.assign(SPY=rr).corr().round(2).to_string())
A=pd.DataFrame({k:X[k]-P[k].mean()*rr for k in X}); print('corr della parte che non e SPY (rend - quota media x SPY)'); print(A.corr().round(2).to_string())
def eff(M): w=np.linalg.eigvalsh(np.corrcoef(M.T)); return w.sum()**2/(w**2).sum(), w[::-1].round(2)
print('scommesse efficaci: rendimenti',eff(X.to_numpy()),' parte attiva',eff(A.to_numpy()))
F=(1-P); print('giorni fuori insieme: nessuna %.2f una %.2f due %.2f tre %.2f quattro %.2f'%tuple((F.sum(axis=1)==i).mean() for i in range(5)))
v=X.mean(axis=1); q=P.mean(axis=1); print('miscela 4: Sh',mis(v,C,rr)['sh'],'annuo',mis(v)['annuo'],'dd',mis(v)['dd'],'esposizione media',q.mean().round(3),'corr con SPY',np.corrcoef(v,rr)[0,1].round(3),'esp max giorni 4 dentro',(P.sum(axis=1)==4).mean())
k=q.mean(); y=k*rr+(1-k)*0; print('SPY alla stessa quota fissa %.2f senza contanti: annuo %.4f dd %.3f Sh %.3f'%(k,mis(y)['annuo'],mis(y)['dd'],mis(y,C)['sh']))
