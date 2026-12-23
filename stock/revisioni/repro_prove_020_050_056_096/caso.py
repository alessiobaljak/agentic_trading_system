from base import *
import gzip,io,time
T0=time.time(); rng=np.random.default_rng(20261223)
P=pd.read_csv(Q+'pos.csv',index_col=0,parse_dates=True); n=len(cal)
rr=r.loc[cal].to_numpy(); cc=C.to_numpy(); no=notte.loc[cal].to_numpy(); gi=giorno.loc[cal].to_numpy()
LATO={20:2e-4,50:1.5e-4,56:1e-4,96:6e-4}
gc=np.r_[1,np.diff(cal.values).astype('timedelta64[D]').astype(int)].astype(float); DEB=.0675/360
def ser(p,k):   # p: (m,n)
    if k==96:
        pv=np.roll(p,1,1); return pv*no+p*gi+(1-(p+pv)/2)*cc-np.abs(p-pv)*6e-4
    dv=np.roll(p,-1,1)-p; return p*rr-LATO[k]*np.abs(dv)-SEC*np.clip(-dv,0,None)
def sh(x): z=x-cc; return z.mean(1)/z.std(1,ddof=1)*252**.5
def ann(x): return np.exp(np.log1p(x).sum(1)*252/n)-1
def ddm(x): e=np.cumprod(1+x,1); m=np.maximum(np.maximum.accumulate(e,1),1); return (e/m-1).min(1)
def lev2(p,k):
    x=ser(p,k); cash=(1-(p+np.roll(p,1,1))/2)*cc if k==96 else 0
    return 2*(x-cash)+np.where(p>0,0,cash)-(p>0)*DEB*gc
def rimescola(p,m):
    """rimescola le durate dei tratti dentro e fuori (alternati)"""
    ch=np.flatnonzero(np.diff(p))+1; b=np.r_[0,ch,len(p)]; L=np.diff(b); v=p[b[:-1]]; out=np.empty((m,len(p)))
    A=L[v==1];B=L[v==0]
    for i in range(m):
        a=rng.permutation(A);c_=rng.permutation(B); first=rng.random()<len(A)/(len(A)+len(B)) if len(A)==len(B) else len(A)>len(B)
        s=[];x,y=(a,c_) if first else (c_,a); vx,vy=(1.,0.) if first else (0.,1.)
        for j in range(max(len(x),len(y))):
            if j<len(x): s.append(np.full(x[j],vx))
            if j<len(y): s.append(np.full(y[j],vy))
        out[i]=np.concatenate(s)
    return out
spy_sh=sh(rr[None])[0]; spy_a=ann(rr[None])[0]; spy_d=ddm(rr[None])[0]; print('SPY',spy_sh.round(4),spy_a.round(4),spy_d.round(4))
for k in (20,50,56,96):
    p=P[str(k)].to_numpy(float); o=ser(p[None],k); so,ao,do=sh(o)[0],ann(o)[0],ddm(o)[0]; l=lev2(p[None],k); lo,ld=ann(l)[0],ddm(l)[0]
    print(k,'vero Sh %.3f ann %.4f dd %.3f | leva2 ann %.4f dd %.3f'%(so,ao,do,lo,ld))
    for nome,M in (('spostati',np.array([np.roll(p,s) for s in range(21,n-21)])),('durate rimescolate',rimescola(p,3000))):
        x=ser(M,k); s,a,d=sh(x),ann(x),ddm(x); y=lev2(M,k); a2,d2=ann(y),ddm(y)
        print('   %-19s n %d: Sh med %.2f p95 %.2f | >=vero %.3f | >SPY %.3f | annuo>=vero %.3f | dd migliore del vero %.3f | leva2 annuo>=vero %.3f | leva2 passa criterio %.3f | leva2 annuo med %.3f'%(nome,len(M),np.median(s),np.percentile(s,95),(s>=so).mean(),(s>spy_sh).mean(),(a>=ao).mean(),(d>=do).mean(),(a2>=lo).mean(),((a2>spy_a)&(d2>=spy_d)).mean(),np.median(a2)))
print(round(time.time()-T0))
