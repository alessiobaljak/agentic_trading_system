from base import *
import gzip,io,time
T0=time.time(); rng=np.random.default_rng(7); n=len(cal); cc=C.to_numpy()
def al(s):
    a=pd.read_csv(io.StringIO(gzip.decompress(open(D+f'alpaca_{s}_1Day_2016-01-01_2024-12-31_all.csv.gz','rb').read()).decode()),index_col=0); a.index=pd.DatetimeIndex([x[:10] for x in a.index]); return a.Close[a.index<=FINE].reindex(cal).pct_change().fillna(0).to_numpy()
RS={s:al(s) for s in ('QQQ','IWM')}; RS['SPY']=r.loc[cal].to_numpy(); RS['IWM-SPY']=.5*RS['IWM']-.5*RS['SPY']
pos=lambda d:int(cal.searchsorted(pd.Timestamp(d),side='right')-1)
mesi=pd.period_range('2016-01','2024-12',freq='M')
tv=lambda p:p.to_timestamp()+pd.Timedelta(days=(4-p.to_timestamp().weekday())%7+14)
fed=pd.read_csv(R+'prova_017/riunioni_fed_2016_2024.csv'); fed=fed[fed.tipo=='programmata']
CAL={'opz':[pos(tv(p)) for p in mesi],'streghe':[pos(tv(p)) for p in mesi if p.month%3==0],'trim':[pos(p.to_timestamp(how='end').normalize()) for p in mesi if p.month%3==0],
 'festa':sorted({cal.searchsorted(h,side='right')-1 for h in feste(cal)}),'fed':[pos(d) for d in fed.giorno_annuncio]}
W=[(-5,0),(-2,0),(-1,0),(-1,1),(0,1),(0,5),(1,5),(-5,5)]
PP=[];nomi=[]
for c_,ev in CAL.items():
    for a,b in W: PP.append(pos20(cal,a,b,ev=sorted(set(ev))).to_numpy()); nomi.append((c_,a,b))
PP=np.array(PP); fest=np.array([x[0]=='festa' for x in nomi]); lungo5=nomi.index(('festa',-5,5))
giorni=np.r_[1,np.diff(cal.values).astype('timedelta64[D]').astype(int)]
def tutte(sh_):
    out={}
    for s in RS:
        rr=np.roll(RS[s],sh_)
        dv=np.abs(np.roll(PP,-1,1)-PP); g=PP*rr
        for segno in (1,-1):
            pr=.03/365*giorni*PP*(0.5 if s=='IWM-SPY' else (1 if segno<0 else 0))
            x=segno*g-dv*2e-4-pr; out[(s,segno)]=x
    return out
def shz(x,con): z=x-(cc if con else 0); return z.mean(1)/z.std(1,ddof=1)*252**.5
def massimi(o,con):
    M=np.array([shz(x,con) for x in o.values()]); return M.max(),M[:,fest].max(), shz(o[('SPY',1)],con)[lungo5], M
v0=massimi(tutte(0),False); v1=massimi(tutte(0),True); print('vero: max 320 %.3f, max festa %.3f, versione %.3f | oltre contanti %.3f %.3f %.3f'%(v0[:3]+v1[:3]))
print('   fra le 320: positive',(v0[3]>0).mean().round(2),'sopra SPY 0,86 lordo:',int((v0[3]>0.86).sum()))
ks=rng.choice(np.arange(21,n-21),700,replace=False); A=[];B=[]
for k in ks:
    o=tutte(k); a=massimi(o,False); b=massimi(o,True); A.append(a[:3]);B.append(b[:3])
A=np.array(A);B=np.array(B)
print('rotazioni',len(ks),'| lordo: max320 >= %.2f: %.3f; max festa 64: %.3f; versione sola: %.3f'%(v0[2],(A[:,0]>=v0[2]).mean(),(A[:,1]>=v0[2]).mean(),(A[:,2]>=v0[2]).mean()),'max320 mediano %.2f p95 %.2f'%(np.median(A[:,0]),np.percentile(A[:,0],95)))
print('   oltre contanti: max320 >= %.2f: %.3f; festa 64: %.3f; sola: %.3f'%(v1[2],(B[:,0]>=v1[2]).mean(),(B[:,1]>=v1[2]).mean(),(B[:,2]>=v1[2]).mean()),'max320>SPY %.3f'%((B[:,0]>0.7343).mean()))
print(round(time.time()-T0))
# altre tre: tutte le varianti sullo SPY ruotate insieme
rr=RS['SPY']
def ruota(M,lato,tipo,nome,scelta,ks=range(21,n-21)):
    dv=np.roll(M,-1,1)-M; 
    def f(k,con=True):
        q=np.roll(rr,k); x=M*q-lato*np.abs(dv)
        if tipo=='c': x=x+(1-np.abs(M))*np.roll(cc,0)
        return shz(x,con)
    v=f(0); X=np.array([f(k) for k in ks]); print(nome,'vero',v.round(3),'| max>=scelta(%.3f): %.3f; max>SPY 0,734: %.3f; sola: %.3f; max mediano %.2f'%(v[scelta],(X.max(1)>=v[scelta]).mean(),(X.max(1)>0.7343).mean(),(X[:,scelta]>=v[scelta]).mean(),np.median(X.max(1))))
w=pd.read_csv(R+'prova_056/risultati/pesi_per_ordine.csv',index_col=0,parse_dates=True); w56=w.reindex(cal).ffill().shift(1).fillna(0).to_numpy().T; ruota(w56,1e-4,'z','56 (8 varianti)',3)
z=pd.read_csv(R+'prova_096/risultati/posizioni.csv',index_col=0,parse_dates=True); z=z[z.index<=FINE]; w96=np.array([z[f'V{i}_SPY'].reindex(cal).to_numpy() for i in (1,2,4,5)]); ruota(w96,6e-4,'c','96 (V1 V2 V4 V5, V3 con TLT esclusa)',2)
def z252(x): q=x.rolling(252); return (x-q.mean())/q.std()
g=lambda nn: su(leggi(D+f'p50_cboe_{nn}.csv')['Close'].astype(float),S.index)
sg=[(~(z252(g('VVIX'))>1)),(~(z252(g('SKEW'))>1)),(~(ratio>1)),(z252(g('COR3M'))>0)]
w50=np.array([q.astype(float).shift(2).loc[cal].to_numpy() for q in sg]); ruota(w50,1.5e-4,'z','50 (B1 B2 B3 B4)',2)
print(round(time.time()-T0))
