from base import *
pd.set_option('display.width',250)
q=pd.read_csv('/home/user/agentic_trading_system/stock/revisioni/repro_prova142_1545.csv'); q=q[(q.simbolo=='SPY')&(q.data<=FINE)]; q.index=pd.to_datetime(q.data)
k=(q.prezzo.reindex(cal)/S['Close'].reindex(cal)); print('rapporto 15:45/chiusura: mancanti',int(k.isna().sum()),'min max',k.min().round(4),k.max().round(4), [str(d.date()) for d in cal[k.isna()]][:6]); k=k.fillna(1.)
def esec(w,lato,fc=False,w0=0.):
    """w[t] = peso dopo l'ordine delle 15:45 del giorno t"""
    wp=w.shift(1).fillna(w0); R=1+r.loc[w.index]; kk=k.loc[w.index]
    x=wp*(R*kk-1)+w*(1/kk-1)*1.0; dv=w-wp
    x=x-lato*dv.abs()-SEC*(-dv).clip(lower=0)
    if fc: x=x+(1-wp)*C.loc[w.index]
    return x
f=lambda m:'annuo %5.2f%% dd %6.1f%% Sh %.3f (SPY %.3f) t %.2f/%.2f  2022 %5.1f%%'%(m['annuo']*100,m['dd']*100,m['sh'],m['sh_spy'],m['t'],m['t_tetto'],m['anni'].get(2022,0)*100)
def st(n,x): print('  %-46s'%n,f(mis(x,C,r)))
def dop(p): return p.shift(-1).fillna(p.iloc[-1])   # peso tenuto domani = peso dopo l'ordine di oggi
print('== 20'); 
for a,b in [(-5,5),(-4,5),(-6,5),(-5,4),(-5,6),(-4,4),(-6,6),(-3,5),(-5,3),(-5,0),(0,5),(1,5),(-7,7),(-3,3)]: st(f'finestra {a} {b}',serie_chiusura(pos20(cal,a,b),2e-4))
for s in (1,2,-1): 
    st(f'ritardo {s} g',serie_chiusura(pos20(cal,sh=s) if s>0 else pos20(cal,-6,4),2e-4))
st('ordine 15:45',esec(dop(pos20(cal)),2e-4)); st('con contanti fuori',serie_chiusura(pos20(cal),2e-4,fuori_contanti=True)); st('costi x2',serie_chiusura(pos20(cal),4e-4)); st('costi 6 pb (0,05+0,01)',serie_chiusura(pos20(cal),6e-4))
print('== 50')
for t in (1.,.8,.9,.95,.98,1.02,1.05,1.1,1.2): st(f'soglia {t} fuori {1-pos50(t).mean():.2f}',serie_chiusura(pos50(t),1.5e-4))
st('ritardo +1 g',serie_chiusura(pos50(rit=3),1.5e-4)); st('ritardo +2 g',serie_chiusura(pos50(rit=4),1.5e-4)); st('impossibile: ordine stesso giorno',serie_chiusura(pos50(rit=1),1.5e-4))
st('ordine 15:45',esec(dop(pos50()),1.5e-4)); st('con contanti fuori',serie_chiusura(pos50(),1.5e-4,fuori_contanti=True)); st('costi x2',serie_chiusura(pos50(),3e-4)); st('costi 6 pb',serie_chiusura(pos50(),6e-4))
# 2011-2015 (sviluppo, non decide)
sig=(~(ratio>1)).astype(float).where(ratio.notna()).shift(2); p=sig[(sig.index>='2011-01-06')]; p=p.fillna(1.)
import base; Cc=contanti(p.index); x=serie_chiusura(p,1.5e-4)
for a,b in (('2011','2015'),('2011','2024')):
    m=mis(x[a:b],Cc,r); print('  50 dal',a,'al',b,f(m),'SPY annuo %.3f'%m['spy_annuo'])
print('== 56'); dec=dec56(); G={}
def pos56(par=dict(),k=1.,rit=0,gd=1,sg=None):
    if sg is None: sg={d:dz(epu,d-pd.Timedelta(days=gd),**par) for d in dec}
    p=pd.Series(np.nan,index=cal)
    for d,v in sg.items():
        i=cal.get_loc(d)+1+rit
        if i<len(cal): p.iloc[i]=0. if v>k else 1.
    return p.ffill().fillna(0.),sg
b56,sg=pos56()
for t in (1.,.8,.9,1.1,1.2,.5,1.5): p,_=pos56(k=t,sg=sg); st(f'soglia {t} fuori {1-p.mean():.2f}',serie_chiusura(p,1e-4))
for nome,par in (('scarto 21 g',dict(lag=21)),('scarto 35 g',dict(lag=35)),('finestra 125',dict(W=125)),('finestra 187',dict(W=187)),('media 4 g',dict(m=4)),('media 6 g',dict(m=6)),('media 7 g',dict(m=7))):
    p,_=pos56(par); st(nome,serie_chiusura(p,1e-4))
for s in (1,2,3,5): st(f'ritardo ordine {s} g',serie_chiusura(pos56(sg=sg,rit=s)[0],1e-4))
for g in (2,3,5,8): st(f'dato di {g} giorni prima',serie_chiusura(pos56(gd=g)[0],1e-4))
st('con contanti fuori',serie_chiusura(b56,1e-4,fuori_contanti=True)); st('costi 6 pb',serie_chiusura(b56,6e-4)); st('ordine 15:45',esec(dop(b56),1e-4))
x=serie_chiusura(b56,1e-4); m=mis(x,C,r); print('  tutti i 2264 giorni (4 giorni fuori all inizio): Sh %.4f SPY %.4f'%(m['sh'],m['sh_spy']))
xs=x.copy(); xs.iloc[:5]=r.loc[cal].iloc[:5]; m=mis(xs,C,r); print('  se partisse dentro lo SPY il 4/1/2016: Sh %.4f SPY %.4f'%(m['sh'],m['sh_spy']))
print('== 96')
for t in (80,64,72,76,78,82,84,88,96): p,_=pos96(q=t); st(f'percentile {t} fuori {1-p.mean():.2f}',serie96(p))
for nome,par in (('finestra 800',dict(W=800)),('finestra 900',dict(W=900)),('finestra 1100',dict(W=1100)),('finestra 1200',dict(W=1200)),('vol 17',dict(m=17)),('vol 19',dict(m=19)),('vol 23',dict(m=23)),('vol 25',dict(m=25)),('senza conferma',dict(conferma=False)),('ritardo 1 g',dict(rit=1)),('ritardo 2 g',dict(rit=2)),('ritardo 5 g',dict(rit=5)),('ritardo 10 g',dict(rit=10))):
    p,_=pos96(**par); st(nome,serie96(p))
p96,seg=pos96(); st('ordine 15:45 (come il demo)',esec(p96,6e-4,fc=True)); st('costi x2',serie96(p96,1.2e-3))
v=vol; ixf=[i for i in seg]; print('  mesi fuori:',[str(S.index[i].date())[:7] for i in seg if seg[i]==0])
# decisione in altro giorno del mese
per=S.index.to_period('M')
def alt(off):
    cur=0.; p=np.zeros(len(S)); V=vol.to_numpy(); fm=[i for i in range(len(S)-1) if per[i+1]!=per[i] and S.index[i]>=pd.Timestamp('2015-12-01')]; seg={}
    for i in fm:
        j=i-off
        if j<0: continue
        s=np.percentile(V[j-1000:j],80); a,b=V[j-1]>s,V[j]>s
        if a==b: cur=0. if b else 1.
        seg[j]=cur
    cur=1. if off else 0.
    for t in range(len(S)):
        if t-1 in seg: cur=seg[t-1]
        p[t]=cur
    return pd.Series(p,index=S.index).loc[cal]
print('  decisione n giorni di borsa prima della fine del mese:',{o:round(mis(serie96(alt(o)),C)['sh'],2) for o in range(0,21)})
