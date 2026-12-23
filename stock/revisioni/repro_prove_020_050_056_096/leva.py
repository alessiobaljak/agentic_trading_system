from base import *
import sys
P=pd.read_csv(Q+'pos.csv',index_col=0,parse_dates=True); P.columns=[20,50,56,96]
q=pd.read_csv('/home/user/agentic_trading_system/stock/revisioni/repro_prova142_1545.csv'); q=q[(q.simbolo=='SPY')&(q.data<=FINE)]; q.index=pd.to_datetime(q.data); K15=(q.prezzo.reindex(cal)/S['Close'].reindex(cal)).to_numpy()
LATO={20:2e-4,50:1.5e-4,56:1e-4,96:6e-4}; Rg=r.loc[cal].to_numpy(); gc=np.r_[np.diff(cal.values).astype('timedelta64[D]').astype(int),1].astype(float)
def conto(w,L,lato,tasso=.0675,ora=None,interessi_cash=False,regol=0,extra_giro=0.):
    """conto in quote e contanti scritto da zero: w[t]= peso dopo l'ordine di oggi (0/1) x L; ribilancio ogni giorno dentro; debito paga tasso/360 sui giorni di calendario fino alla seduta dopo."""
    V=np.empty(len(w)); qv=0.; cash=1.; px=1.; ultimo=0.
    for t in range(len(w)):
        pc=px*(1+Rg[t]); pt=pc*(1 if ora is None else ora[t])
        eq=cash+qv*pt; vol=w[t]*L*eq/pt; d=vol-qv; val=abs(d)*pt
        cash-=d*pt+val*lato+(SEC*val if d<0 else 0); qv=vol
        V[t]=cash+qv*pc; px=pc
        if cash<0: cash+=cash*tasso/360*gc[t]
        elif interessi_cash: cash+=cash*C.iloc[t]
    return pd.Series(V,index=cal)
def f(V):
    x=V.pct_change(); x.iloc[0]=V.iloc[0]-1; m=mis(x,C,r); return x,m
dop=lambda p:p.shift(-1).fillna(p.iloc[-1]).to_numpy()
sp=r.loc[cal]; print('SPY annuo %.4f dd %.4f'%(mis(sp)['annuo'],mis(sp)['dd']))
tab=pd.read_csv(R+'prova_118/risultati/singole_leva2.csv'); tab=tab[(tab.periodo=='2016-2024')]
for k in P:
    w=dop(P[k]) if k!=96 else None
    for L in (1.,2.):
        if k==96:   # ordine all'apertura: approssimo con conto a due tempi
            p=P[96].to_numpy(); ora=(S['Open']/S['Close']).loc[cal].to_numpy(); V=conto(p,L,6e-4,ora=ora,interessi_cash=True)
        else: V=conto(w,L,LATO[k])
        x,m=f(V); t=tab[(tab.strategia==str(k))&(tab.leva==L)].iloc[0]
        print(k,'leva',L,'mio annuo %.4f dd %.4f | pagina %.4f %.4f'%(m['annuo'],m['dd'],t.annuo,t.discesa),'| Sh %.3f t %.2f anni non pos %s giorno peggiore %.3f'%(m['sh'],m['t_tetto'],[a for a,b in m['anni'].items() if b<=0],x.min()), 'SPY meglio negli anni',sum(mis(sp)['anni'][a]>b for a,b in m['anni'].items()))
    w2=dop(P[k]) if k!=96 else P[96].to_numpy()
    x,m=f(conto(w2,2.,LATO[k],ora=K15,interessi_cash=(k==96))); print('     come il demo, 15:45: annuo %.4f dd %.4f'%(m['annuo'],m['dd']))
    e=x; pd.Series(e).to_csv(Q+f'lev2_{k}.csv')
# le quattro insieme, parti fisse, debito di gruppo
def gruppo(L,ora=None,nomi=(20,50,56,96)):
    W={k:(dop(P[k]) if k!=96 else P[96].to_numpy()) for k in nomi}; c={k:1. for k in nomi}; qv={k:0. for k in nomi}; px=1.; V=np.empty(len(cal))
    for t in range(len(cal)):
        pc=px*(1+Rg[t]); pt=pc*(1 if ora is None else ora[t]); tot=0
        for k in nomi:
            eq=c[k]+qv[k]*pt; vol=W[k][t]*L*eq/pt; d=vol-qv[k]; val=abs(d)*pt; c[k]-=d*pt+val*LATO[k]+(SEC*val if d<0 else 0); qv[k]=vol
        deb=max(0,-sum(c.values())); neg=sum(-min(0,c[k]) for k in nomi)
        V[t]=sum(c[k]+qv[k]*pc for k in nomi); px=pc
        for k in nomi:
            if c[k]<0 and deb>0: c[k]-=deb*.0675/360*gc[t]*(-c[k])/neg
    return pd.Series(V/len(nomi),index=cal)
for L in (1.,2.):
    x,m=f(gruppo(L)); print('le quattro insieme leva',L,'annuo %.4f dd %.4f Sh %.3f'%(m['annuo'],m['dd'],m['sh']),{a:round(b*100,1) for a,b in m['anni'].items()})
x,m=f(gruppo(2.,ora=K15)); print('  alle 15:45: annuo %.4f dd %.4f'%(m['annuo'],m['dd']))
# SPY a quota fissa pari all'esposizione media delle quattro a leva 2, stesso debito
for L in (1.,1.25,1.35,1.5,2.): x,m=f(conto(np.ones(len(cal)),L,1.5e-4)); print('SPY fisso a leva %.2f: annuo %.4f dd %.4f Sh %.3f'%(L,m['annuo'],m['dd'],m['sh']))
