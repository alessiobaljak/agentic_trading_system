from base import *
z=zeta(netto()); e=quote_v1(z); ob=a_T0(e); d=conto(ob,*P1)
print("dev. di z: 2009-12",round(z[:"2012"].std(),2),"2016-24",round(z["2016":].std(),2),"2019-24",round(z["2019":].std(),2),"| dev. dei resti stimata a fine 2015 e 2024 contro quella vera dei 60 mesi prima")
n=netto();
for a in ("2015-12","2024-11"):
    v=n[:a].to_numpy(); X=np.c_[np.ones(len(v)-1),v[:-1]]; b=np.linalg.lstsq(X,v[1:],rcond=None)[0]; r=v[1:]-X@b; print("  ",a,"tutta la storia",round(r.std(ddof=1),3),"ultimi 60 mesi",round(r[-60:].std(ddof=1),3))
# aggiunta giornaliera V1-SPY
for k,x in (("2016-24",d),("2019-24",d.loc["2019":]),("2021-24",d.loc["2021":]),("2010-15",conto(ob,*P3))):
    g=x.x-x.spy; print(k,"aggiunta giornaliera: annua",round(252*100*g.mean(),2),"t",round(t_nw(g),2),"t tetto",round(t_nw(g,tetto=True),2),"beta",round(np.cov(x.x,x.spy)[0,1]/x.spy.var(),3),"alfa annua",round(25200*((x.x-x.c).mean()-np.cov(x.x,x.spy)[0,1]/x.spy.var()*(x.spy-x.c).mean()),2),"composto",round(100*(ann(x.x)-ann(x.spy)),2))
# mesi: percorsi per quota
i0=CAL.searchsorted(pd.Timestamp("2016-01-01"))-1; T=[i for i in FM if i>=i0]
QV=(0.5,1.0,1.5); fine=[];mn=[];mx=[];di=[]
for a,b in zip(T[:-1],T[1:]):
    ps=np.cumprod(1+TR["SPY"][a+1:b+1]); pl=np.cumprod(1+TR["SSO"][a+1:b+1]); pc=np.cumprod(1+CASH[a+1:b+1]); r=[]
    for q in QV:
        w=q*ps+(1-q)*pc if q<=1 else (2-q)*ps+(q-1)*pl; w0=np.r_[1,w]; r.append((w[-1],w.min(),w.max(),(w0/np.maximum.accumulate(w0)).min()))
    r=np.array(r); fine.append(r[:,0]); mn.append(r[:,1]); mx.append(r[:,2]); di.append(r[:,3])
fine,mn,mx,di=map(np.array,(fine,mn,mx,di)); N=len(fine)
qi=np.array([QV.index(ob[a]) for a in T[:-1]]); mesi=[CAL[b] for b in T[1:]]; j19=next(i for i,m in enumerate(mesi) if m.year==2019)
def costi(Q):   # Q (prove, mesi) indici
    q=np.array(QV)[Q]; ws=np.where(q<=1,q,2-q); wl=np.maximum(q-1,0)
    a=np.concatenate([np.ones((len(q),1)),ws[:,:-1]],1); b=np.concatenate([np.zeros((len(q),1)),wl[:,:-1]],1)
    return np.abs(ws-a)*2e-4+np.abs(wl-b)*5e-4+(np.maximum(a-ws,0)+np.maximum(b-wl,0))*SEC
def tutto(Q,da=0):
    V=np.ones(len(Q)); pk=np.ones(len(Q)); w=np.ones(len(Q)); C=costi(Q)
    for i in range(da,N):
        k=Q[:,i]; V=V*(1-C[:,i]); w=np.minimum(w,np.minimum(V*mn[i][k]/pk,di[i][k])); pk=np.maximum(pk,V*mx[i][k]); V=V*fine[i][k]
    return V**(12/(N-da))-1,w-1
uno=np.ones((1,N),int); s16,s19=tutto(uno),tutto(uno,j19); v16,v19=tutto(qi[None]),tutto(qi[None],j19)
print("controllo: V1",v16,v19,"SPY",s16,s19)
rng=np.random.default_rng(42); K=50000
Q=np.argsort(rng.random((K,N)),1); Q=qi[Q]
a16,a19=tutto(Q),tutto(Q,j19); tol=1e-9
c16=(a16[0]>s16[0])&(a16[1]>=s16[1]-tol); c19=(a19[0]>s19[0])&(a19[1]>=s19[1]-tol)
print(f"rimescolati {K}: criterio 2016-24 {c16.mean():.3f}, 2019-24 {c19.mean():.3f}, tutti e due {(c16&c19).mean():.3f}")
print(f"  rende piu' dello SPY in tutti e due {((a16[0]>s16[0])&(a19[0]>s19[0])).mean():.3f}; discesa non peggiore 2016-24 {(a16[1]>=s16[1]-tol).mean():.3f}")
V6=(0.1280,0.1369); print(f"  sopra V6 in tutti e due {((a16[0]>V6[0])&(a19[0]>V6[1])).mean():.3f}; lettura intera (criterio due volte e sopra V6) {(c16&c19&(a16[0]>V6[0])&(a19[0]>V6[1])).mean():.3f}")
print(f"  percentile di V1: 2016-24 {100*(a16[0]<v16[0]).mean():.1f}; 2019-24 {100*(a19[0]<v19[0]).mean():.1f}")
Q2=qi.copy()[None].repeat(K,0); sub=qi[j19:]; Q2[:,j19:]=sub[np.argsort(rng.random((K,N-j19)),1)]; b19=tutto(Q2,j19); print(f"  rimescolando solo dentro il 2019-24: percentile {100*(b19[0]<v19[0]).mean():.1f}")
# V6: contro i suoi rimescolamenti, e un V6 con le stesse attivazioni di V1
for nome,zz in (("V6",z_prezzo()),("V6 senza media",z_prezzo(True))):
    o=a_T0(quote_v1(zz)); q6=np.array([QV.index(o[a]) for a in T[:-1]]); w16,w19=tutto(q6[None]),tutto(q6[None],j19)
    U=q6[np.argsort(rng.random((20000,N)),1)]; u16,u19=tutto(U),tutto(U,j19)
    print(nome,"annuo",w16[0],w19[0],"percentile nei suoi rimescolamenti",100*(u16[0]<w16[0]).mean(),100*(u19[0]<w19[0]).mean())
zz=z_prezzo(); s=zz[(zz.index>="2015-12-01")&(zz.index<"2024-12-01")]; r=s.rank(); q6=np.where(r<=12,2,np.where(r>len(r)-5,0,1)); w=tutto(q6[None]); w2=tutto(q6[None],j19)
print("V6 con le stesse attivazioni di V1 (5 mesi a 0,5 e 12 a 1,5, i piu' estremi, col senno di poi): annuo",w[0],w2[0],"discesa",w[1])
# ricampionamento a blocchi di 63 sedute: V1 rende piu' dello SPY?
for k,x in (("2016-24",d),("2019-24",d.loc["2019":])):
    L=len(x); A=np.log1p(x.x.to_numpy())-np.log1p(x.spy.to_numpy()); st=rng.integers(0,L,(5000,L//63+1)); ix=((st[:,:,None]+np.arange(63))%L).reshape(5000,-1)[:,:L]; print(k,"blocchi: probabilita' che V1 renda piu' dello SPY",(A[ix].sum(1)>0).mean())
# clima
p=pd.Series(np.cumprod(1+np.nan_to_num(TR["SPY"])),index=CAL); m200=p.rolling(200).mean(); mas=p/p.cummax()-1
cl=pd.Series(np.where(mas<-.10,"ribasso",np.where(p>m200,"rialzo","laterale")),index=CAL).shift(1)
for k in ("rialzo","laterale","ribasso"):
    x=d[cl.reindex(d.index)==k]; print(k,len(x),"sedute; aggiunta in punti l'anno del periodo intero",round(100*(x.x-x.spy).sum()/9,2))
g=(d.x-d.spy); gg=g.sort_values(ascending=False); print("5 giorni migliori: somma",round(100*gg.iloc[:5].sum(),2),"su",round(100*g.sum(),2),"punti;",[str(i.date()) for i in gg.index[:5]])
print("Sortino",[round(252*(d[c]-d.c).mean()/(np.sqrt((np.minimum(d[c]-d.c,0)**2).mean())*np.sqrt(252)),2) for c in ("x","spy")],"sedute sotto il massimo consecutive",[int((lambda e:(e<e.cummax()).astype(int).groupby((e>=e.cummax()).cumsum()).sum().max())((1+d[c]).cumprod())) for c in ("x","spy")])
