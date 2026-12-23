from base import *
import re
P=pd.read_csv(Q+'pos.csv',index_col=0,parse_dates=True); P.columns=[20,50,56,96]; n=len(cal); rr=r.loc[cal].to_numpy(); cc=C.to_numpy()
gc=np.r_[1,np.diff(cal.values).astype('timedelta64[D]').astype(int)].astype(float)
# 1. quante delle versioni aperte battono la borsa nel 2025-26, divise per il 2016-24 (tabella pubblicata)
righe=[l for l in open('/home/user/agentic_trading_system/stock/ELENCO_PROVE.md').read().split('\n')[205:300] if l.startswith('| ') and '┃' in l]
num=lambda s: float(re.search(r'-?\d+,\d+',s.replace('−','-').replace('+','')).group().replace(',','.')) if re.search(r'\d+,\d+',s) else np.nan
T=[]
for l in righe:
    c=[x.strip() for x in l.strip('|').split('|')]
    a=c[2].replace('−','-'); a=float(re.findall(r'-?\d+,\d+',a)[-1].replace(',','.')) if re.search(r'\d,\d',a) else np.nan
    b=c[-1].replace('−','-'); b=float(re.findall(r'-?\d+,\d+',b)[0].replace(',','.')) if re.search(r'\d,\d',b) else np.nan
    T.append((c[0],a,b))
T=pd.DataFrame(T,columns=['p','svil','chiuso']); U=T.dropna(); g=U.svil>0.734; h=U.chiuso>0.463
print('versioni con i due numeri',len(U),'| sopra lo SPY nel 2016-24:',int(g.sum()),'di queste sopra nel 2025-26:',int((g&h).sum()),list(U.p[g&h]),'| sotto nel 2016-24:',int((~g).sum()),'di queste sopra nel 2025-26:',int((~g&h).sum()))
# 2. peso statistico del 2025-26: errore della differenza di Sharpe
for k,(s,rho) in {20:(.829,.49),50:(.744,.64),56:(.609,.81),96:(.551,.64)}.items():
    y=488/252; se=np.sqrt(2*(1-rho)/y); d=s-.463; print(k,'differenza %.2f, errore %.2f, z %.2f, prob %.2f'%(d,se,d/se,norm.cdf(d/se)))
for k,rho in {20:.49,50:.64,56:.81,96:.64}.items():
    print('  ',k,'2016-24: errore della differenza di Sharpe %.2f'%np.sqrt(2*(1-rho)/(2264/252)))
# 3. le quattro insieme ruotate
L={20:2e-4,50:1.5e-4,56:1e-4,96:6e-4}
def mix(k,lev=1):
    x=0
    for a in P:
        p=np.roll(P[a].to_numpy(),k); dv=np.abs(np.roll(p,-1)-p); x=x+(lev*(p*rr-L[a]*dv)-(p>0)*(lev-1)*(.0675/360)*gc+(0 if a!=96 or lev>1 else (1-p)*cc))/4
    return x
s=lambda x:(x-cc).mean()/(x-cc).std(ddof=1)*252**.5; ann=lambda x:np.prod(1+x)**(252/n)-1
a0=mix(0);b0=mix(0,2); A=np.array([[s(mix(k)),ann(mix(k,2)),dd(mix(k,2))] for k in range(21,n-21)]); print('miscela vera Sh %.3f lev2 %.4f dd %.3f'%(s(a0),ann(b0),dd(b0)),'| ruotata: Sh mediana %.2f p95 %.2f; >=vera %.3f; >SPY %.3f; lev2 annuo mediano %.3f; >=vero %.3f; passa criterio %.3f'%(np.median(A[:,0]),np.percentile(A[:,0],95),(A[:,0]>=s(a0)).mean(),(A[:,0]>.734).mean(),np.median(A[:,1]),(A[:,1]>=ann(b0)).mean(),((A[:,1]>.1441)&(A[:,2]>=-.3372)).mean()))
# 4. la 20 giorno per giorno intorno alla festa, due periodi
ix=S.index[(S.index>='1993-02-01')&(S.index<='2015-12-31')]; non=pd.to_datetime(['1994-04-27','2001-09-11','2001-09-12','2001-09-13','2001-09-14','2004-06-11','2007-01-02','2012-10-29','2012-10-30'])
for nome,iy in (('1993-2015',ix),('2016-2024',cal)):
    ev=sorted({iy.searchsorted(h,side='right')-1 for h in feste(iy) if h not in non}); R_=r.loc[iy].to_numpy(); print(nome,len(ev),{j:round(np.nanmean([R_[e+j] for e in ev if 0<=e+j<len(iy)])*1e4,1) for j in range(-8,10)},'media di tutti %.1f'%(np.nanmean(R_)*1e4))
