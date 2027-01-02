"""Prova 82, ricerca: le misure comuni ai programmi di ricerca (prezzi di mezzo, movimenti divisi per il normale di quelle ore, guadagno in avanti, indici delle valute, caratteristiche per i modelli)."""
import sys, time
from forex.ricerca.prova_082.lab import *
p=pannello(); d,s=costi(); xf,ok=esecuzione(); mid=xf*(1+(d-7e-5)/2); su,giu=notti()
an,ora,gs=p['anno'],p['ora'],p['gs']; T,N=mid.shape
lm=np.log(mid); 
# prezzo di mezzo alla fine dell'ora (c) -> noto per l'esecuzione dell'ora dopo
cm=pd.DataFrame(p['c']).ffill().to_numpy()*(1+(d-7e-5)/2); lc=np.log(cm)
rh=np.nan_to_num(np.diff(lc,axis=0,prepend=lc[:1]))
rh[np.abs(rh)>0.15]=0
def stagione_var(giorni=20):
    k=(ora-17)%24; v=np.full_like(rh,np.nan)
    for h in range(24):
        i=np.where(k==h)[0]; v[i]=pd.DataFrame(rh[i]**2).rolling(giorni,min_periods=10).mean().shift(1).to_numpy()
    return v
sv=stagione_var(); csv=np.cumsum(np.nan_to_num(sv),0)
def lag(a,L): 
    o=np.full_like(a,np.nan); o[L:]=a[:-L]; return o
# segnali noti alla fine dell'ora t-1, usati all'esecuzione in t
def zmossa(L):
    m=lc-lag(lc,L); v=np.sqrt(csv-lag(csv,L)); z=m/np.where(v>0,v,np.nan); return lag(z,1)
def avanti(H):
    o=np.full_like(lm,np.nan); o[:-H]=lm[H:]-lm[:-H]; return o
vg=np.sqrt(pd.DataFrame(rh**2).rolling(480,min_periods=200).mean().to_numpy()*24); vg=lag(vg,1)   # ampiezza di un giorno, nota
# forza delle valute: media dei movimenti contro le altre principali (dal dollaro)
V=[v for v in "USD EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()]
def indice_valute():
    # log prezzo in dollari di ogni valuta
    o={}
    allv=sorted({c[:3] for c in TUTTE}|{c[3:] for c in TUTTE})
    for v in allv:
        if v=='USD': o[v]=np.zeros(T)
        elif v+'USD' in TUTTE: o[v]=lc[:,TUTTE.index(v+'USD')]
        else: o[v]=-lc[:,TUTTE.index('USD'+v)]
    return o
IV=indice_valute(); G8="USD EUR GBP JPY CHF AUD NZD CAD".split()
M8=np.mean([IV[v] for v in G8],0)
def forza(v,L):
    x=IV[v]-M8; m=x-np.r_[np.full(L,np.nan),x[:-L]]
    sd=np.sqrt(pd.Series((np.diff(x,prepend=x[0]))**2).rolling(480,min_periods=200).mean().to_numpy()*L); return np.r_[np.nan,(m/sd)[:-1]]
def costruisci(H):
    """caratteristiche per tutte le coppie: matrici T x N"""
    X={}
    for L in (1,2,4,8,12,24,48,120,240,480): X[f'z{L}']=zmossa(L)
    hi={};
    for L in (24,120,480):
        h=pd.DataFrame(np.log(pd.DataFrame(p['h']).ffill())).rolling(L,min_periods=L//2).max().to_numpy(); l=pd.DataFrame(np.log(pd.DataFrame(p['l']).ffill())).rolling(L,min_periods=L//2).min().to_numpy()
        cc=np.log(pd.DataFrame(p['c']).ffill().to_numpy()); X[f'pos{L}']=lag((cc-l)/np.where(h>l,h-l,np.nan)-.5,1)
    for L in (4,24,120):
        fv={v:forza(v,L) for v in IV}
        X[f'fb{L}']=np.column_stack([fv[c[:3]] for c in TUTTE]); X[f'fq{L}']=np.column_stack([fv[c[3:]] for c in TUTTE])
    f=avanti(H); k=(ora-17)%24
    for W in (20,60,250):
        st=np.full_like(f,np.nan)
        for h in range(24):
            i=np.where(k==h)[0]; lagd=int(np.ceil(H/24))+1
            st[i]=pd.DataFrame(f[i]).rolling(W,min_periods=W//2).mean().shift(lagd).to_numpy()
        X[f'st{W}']=st/vg
    ts=ar.tassi().reindex(p['giorno'],method='ffill')
    X['tasso']=np.column_stack([(ts[c[:3]]-ts[c[3:]]).to_numpy() for c in TUTTE])*100
    v4=np.sqrt((csv-lag(csv,24)));rv=pd.DataFrame(rh**2); X['agit']=lag(np.sqrt(rv.rolling(24).sum().to_numpy())/np.where(v4>0,v4,np.nan),1)
    X['vg']=vg*100
    for nome in ('SPXUSD','XAUUSD','BCOUSD'):
        q=pd.read_parquet(D/'ore'/f'{nome}.parquet')['c']; q.index=pd.DatetimeIndex(q.index).as_unit('ns'); q=np.log(q.reindex(p['t']).ffill())
        for L in (2,12,48): X[f'{nome[:3]}{L}']=np.repeat((q-q.shift(L)).shift(1).to_numpy()[:,None],N,1)*100
    X['ora']=np.repeat(k[:,None],N,1); X['gs']=np.repeat(gs[:,None],N,1); X['cop']=np.repeat(np.arange(N)[None],T,0)
    return X,f
