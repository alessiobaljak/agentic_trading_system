"""Prova 82, ricerca larga con il conto ora per ora: gruppo x durata del movimento x soglia x fascia x filtro x tenuta x verso. Con un seme i segnali sono spostati nel tempo.
  PYTHONPATH=. python3 -m forex.ricerca.prova_082.ricerca_larga PARTE PARTI [SEME]"""
# ricerca larga con il conto vero ora per ora: gruppo x durata del movimento x tenuta x soglia x fascia x filtro x verso
import sys
from forex.ricerca.prova_082.misure import *
import numba as nb
parte,parti=int(sys.argv[1]),int(sys.argv[2]); seme=int(sys.argv[3]) if len(sys.argv)>3 else 0
E8=set("USD EUR GBP JPY CHF AUD NZD CAD".split()); ix=lambda f:[j for j,c in enumerate(TUTTE) if f(c)]
g8=lambda c:{c[:3],c[3:]}<=E8
PO={'usd7':ix(lambda c:g8(c) and 'USD' in c),'incroci':ix(lambda c:g8(c) and 'USD' not in c),'yen':ix(lambda c:g8(c) and 'JPY' in c),'euro':ix(lambda c:g8(c) and 'EUR' in c),'vicine':ix(lambda c:c in "AUDNZD AUDCAD NZDCAD EURGBP EURCHF GBPCHF CADCHF AUDCHF NZDCHF EURCAD".split()),
 'nord':ix(lambda c:'SEK' in c or 'NOK' in c),'est':ix(lambda c:c in 'USDPLN USDHUF USDCZK EURPLN EURHUF'.split()),'lontane':ix(lambda c:c in 'USDMXN USDZAR ZARJPY'.split()),'lira':ix(lambda c:'TRY' in c),'asia':ix(lambda c:c in('USDSGD','SGDJPY'))}
for v in ('GBP','AUD','NZD','CAD','CHF'): PO[v.lower()]=ix(lambda c,v=v:g8(c) and v in c)
ag=np.sqrt(pd.DataFrame(rh**2).rolling(48,min_periods=24).mean().to_numpy())/np.sqrt(pd.DataFrame(rh**2).rolling(1440,min_periods=480).mean().to_numpy()); ag=np.nan_to_num(lag(ag,1),nan=1)
LS=[(4,8),(12,24),(24,48,72),(96,168),(240,480)]; HS=(8,24,48,96,240); TH=(1,1.5,2,2.5); FA={'18-23':(18,23),'0-5':(0,5),'6-11':(6,11),'12-16':(12,16)}; FI=('tutti','fresco','esteso','agitato','calmo')
Zt={L:np.nan_to_num(zmossa(L)) for l in LS for L in l}; z240=Zt[240]
if seme:
    rng=np.random.default_rng(seme); sh=120*int(rng.integers(12,380)); s_=rng.choice([-1,1]); Zt={k_:np.roll(v,sh,0)*s_ for k_,v in Zt.items()}; z240=Zt[240]; ag=np.roll(ag,sh,0)
r=np.zeros_like(xf); r[:-1]=np.nan_to_num(xf[1:]/xf[:-1]-1); w=np.nan_to_num(0.01/vg); gi=pd.factorize(p['giorno'])[0]; gd=pd.DatetimeIndex(pd.Series(p['giorno']).groupby(gi).first()); GY=gd.year.to_numpy(); nG=gi.max()+1
@nb.njit
def conto_nb(sig,w,r,df,sc,su,giu,gi,nG,H,cap):
    T,N=sig.shape; q=np.zeros(N); acc=np.zeros(N); lordo=np.zeros(nG); costo=np.zeros(nG); nv=np.zeros(nG); lev=0.0
    for t in range(T):
        tot=0.0; nq=np.zeros(N)
        for j in range(N):
            # notte su quello che avevo
            if q[j]>0: nv[gi[t]]+=q[j]*su[t,j]
            elif q[j]<0: nv[gi[t]]-=q[j]*giu[t,j]
            acc[j]+=sig[t,j]
            if t>=H: acc[j]-=sig[t-H,j]
            x=acc[j]*w[t,j]; x=min(2.5,max(-2.5,x)) if abs(acc[j])>1e-9 else 0.0; nq[j]=x; tot+=abs(x)
        k_=1.0 if tot<=cap else cap/tot
        for j in range(N):
            x=nq[j]*k_; dq=x-q[j]
            if dq!=0: costo[gi[t]]+=abs(dq)*sc[j]+(dq*df[t,j] if dq>0 else 0.0); q[j]=x
            lordo[gi[t]]+=x*r[t,j]
        lev+=min(tot,cap)
    return lordo,costo,nv,lev/T
su_n,giu_n=su,giu; out=[]; t0=time.time(); tutte_=[(g,l) for g in PO for l in LS]; anni_=range(2013,2021)
for g,l in tutte_[parte::parti]:
    J=np.array(PO[g]); ww=np.ascontiguousarray(w[:,J]*np.sqrt(3/len(J))*1.5); rr,dd_,ss,s1,s2,okj=(np.ascontiguousarray(a) for a in (r[:,J],d[:,J],s[J],su_n[:,J],giu_n[:,J],ok[:,J]))
    for thr in TH:
        for fn,(a,b) in FA.items():
            m=((ora>=a)&(ora<=b))[:,None]&okj
            for fi in FI:
                sig=np.zeros((T,len(J)))
                for L in l:
                    z=Zt[L][:,J]; v=np.sign(z); k_=m&(np.abs(z)>thr)
                    if fi=='fresco': k_=k_&(v*z240[:,J]<1)
                    elif fi=='esteso': k_=k_&(v*z240[:,J]>1.5)
                    elif fi=='agitato': k_=k_&(ag[:,J]>1.15)
                    elif fi=='calmo': k_=k_&(ag[:,J]<.9)
                    sig+=np.where(k_,v,0)
                if np.abs(sig).sum()<200: continue
                sig/=len(l)*(b-a+1)
                for H in HS:
                    for vs in (1,-1):
                        lo,co,nv,lev=conto_nb(sig*vs,ww,rr,dd_,ss,s1,s2,gi,nG,H,5.0); e=lo-co+nv; x=e[GY>=2016]; sh16=x.mean()/(x.std()+1e-12)*16.12; y=[e[GY==a_].sum()*100 for a_ in anni_]; ee=e[GY>=2013]
                        out.append((g,str(l),thr,fn,fi,H,vs,sh16,ee.mean()/(ee.std()+1e-12)*16.12,x.mean()*26000,lev,*np.round(y,1)))
    if not seme: print(g,l,round(time.time()-t0),len(out),flush=True)
q=pd.DataFrame(out,columns='gruppo L thr fascia filtro H verso sh16 sh13 anno lev a13 a14 a15 a16 a17 a18 a19 a20'.split()); q.to_csv(D/f'larga_{seme}_{parte}.csv',index=False)
Y16=['a16','a17','a18','a19','a20']; Y13=['a13','a14','a15']+Y16
print('seme',seme,'parte',parte,len(q),'sh16 massimo',round(q.sh16.max(),2),'5 anni su 5',int((q[Y16]>0).all(axis=1).sum()),'8 su 8',int((q[Y13]>0).all(axis=1).sum()),'sh16>1 e 5 su 5',int(((q[Y16]>0).all(axis=1)&(q.sh16>1)).sum()),flush=True)
