"""Prova 82, ricerca: il catalogo di regole semplici, la scelta di ogni anno col solo passato e la stessa ricerca su segnali spostati nel tempo.
  PYTHONPATH=. python3 -m forex.ricerca.prova_082.catalogo PRIMO ULTIMO      (0 = segnali veri)"""
# catalogo di regole: segnale x soglia x ora d'entrata x durata x gruppo; guadagno netto per giorno, in unita' di rischio; scelta ogni anno col solo passato
from forex.ricerca.prova_082.misure import *
import numba as nb
k=(ora-17)%24; gi=pd.factorize(p['giorno'])[0]; G=gi.max()+1; pos_=np.full((G,24),-1); pos_[gi,k]=np.arange(T)
gd=pd.DatetimeIndex(pd.Series(p['giorno']).groupby(gi).first()); GY=gd.year.to_numpy(); GW=gd.dayofweek.to_numpy()
ix=lambda f:np.array([j for j,c in enumerate(TUTTE) if f(c)])
E8=set("USD EUR GBP JPY CHF AUD NZD CAD".split())
POOL={'usd7':ix(lambda c:c in "EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD".split()),'tutte8':ix(lambda c:{c[:3],c[3:]}<=E8),'yen':ix(lambda c:'JPY' in c and {c[:3],c[3:]}<=E8),
 'euro':ix(lambda c:c[:3]=='EUR' and {c[:3],c[3:]}<=E8 and c!='EURUSD'),'vicine':ix(lambda c:c in "AUDNZD AUDCAD NZDCAD EURGBP EURCHF GBPCHF CADCHF AUDCHF NZDCHF".split()),
 'nord':ix(lambda c:('SEK' in c or 'NOK' in c)),'emerg':ix(lambda c:c in EMERGENTI and 'TRY' not in c and c!='EURCZK'),'lira':ix(lambda c:'TRY' in c),'asia':ix(lambda c:c in('USDSGD','SGDJPY'))}
PN=list(POOL); pidx=np.concatenate([POOL[n] for n in PN]); pst=np.r_[0,np.cumsum([len(POOL[n]) for n in PN])]
HH=np.array([2,4,8,16,24,48,72,120,240])
# notti: parte che cambia segno (differenza dei tassi) e margine, cumulate
def notti_div():
    g=p['giorno']; nuovo=np.r_[False,g[1:]!=g[:-1]]; prima=pd.DatetimeIndex(np.r_[g[:1],g[:-1]])[nuovo]; prima=prima.where(prima>=pd.Timestamp('2016-01-04'),pd.Timestamp('2016-01-04')+pd.to_timedelta(prima.dayofweek,unit='D'))
    a=np.zeros((T,N)); b=np.zeros((T,N))
    for j,c in enumerate(TUTTE):
        u=spese.notte(c,prima,1); w=spese.notte(c,prima,-1); a[nuovo,j]=(u-w)/2; b[nuovo,j]=-(u+w)/2
    return np.cumsum(a,0),np.cumsum(b,0)
CA,CB=notti_div()
FW=np.stack([np.nan_to_num(avanti(int(H)),nan=np.nan) for H in HH]).astype(np.float32)
SA=np.stack([np.r_[CA[H:]-CA[:-H],np.zeros((H,N))] for H in HH]).astype(np.float32); SB=np.stack([np.r_[CB[H:]-CB[:-H],np.zeros((H,N))] for H in HH]).astype(np.float32)
GR=(FW+SA)/vg[None]; CO=((d+2*s)[None]+SB)/vg[None]; GR=GR.astype(np.float32); CO=CO.astype(np.float32); OKB=ok&np.isfinite(vg)&(vg>0)
@nb.njit(parallel=False,cache=False)
def calcola(S,thr,pos_,GR,CO,OKB,GW,pidx,pst,HH):
    G=pos_.shape[0]; nP=len(pst)-1; nH=len(HH); out=np.zeros((24,nH,nP,G),np.float32); cos=np.zeros((24,nH,nP,G),np.float32); cnt=np.zeros((24,nP),np.int64)
    for g in range(G):
        for h in range(24):
            t=pos_[g,h]
            if t<0: continue
            for q in range(nP):
                n=0
                for a in range(pst[q],pst[q+1]):
                    j=pidx[a]; z=S[t,j]
                    if abs(z)>thr and OKB[t,j]: n+=1
                if n==0: continue
                cnt[h,q]+=n; w=1/np.sqrt(n)
                for a in range(pst[q],pst[q+1]):
                    j=pidx[a]; z=S[t,j]
                    if abs(z)>thr and OKB[t,j]:
                        sg=1.0 if z>0 else -1.0
                        for i in range(nH):
                            if GW[g]==4 and HH[i]<=24 and h+HH[i]>24: continue
                            f=GR[i,t,j]
                            if f==f: out[h,i,q,g]+=w*sg*f; cos[h,i,q,g]+=w*CO[i,t,j]
    return out,cos,cnt
def segnali():
    o={}
    for L in (1,2,4,6,8,12,16,24,48,72,120,240,480): o[f'z{L}']=zmossa(L)
    c_=pd.DataFrame(p['c']).ffill(); h_=pd.DataFrame(p['h']).ffill(); l_=pd.DataFrame(p['l']).ffill()
    for L in (24,120,480):
        hi=h_.rolling(L,min_periods=L//2).max().to_numpy(); lo=l_.rolling(L,min_periods=L//2).min().to_numpy(); q=(c_.to_numpy()-lo)/np.where(hi>lo,hi-lo,np.nan)
        o[f'bordo{L}']=lag(np.clip((q-.5)*6,-3,3),1)        # oltre 2,5 = vicino al massimo
    # segnali presi dalle altre valute: dollaro medio e yen, col segno del legame degli ultimi 60 giorni
    dG=np.diff(M8,prepend=M8[0]); yj=IV['JPY']-M8; dJ=np.diff(yj,prepend=0)
    for nome,x in (('doll',dG),('yen',dJ)):
        xs=pd.Series(x); vx=(xs**2).rolling(1440,min_periods=480).mean().to_numpy()
        co=pd.DataFrame(rh*x[:,None]).rolling(1440,min_periods=480).mean().to_numpy(); cr=co/np.sqrt(vx[:,None]*(pd.DataFrame(rh**2).rolling(1440,min_periods=480).mean().to_numpy()))
        cx=np.cumsum(x); cv=np.cumsum(np.nan_to_num(x**2))
        for L in (4,12,24,72):
            zx=(cx-lag(cx,L))/np.sqrt(vx*L); o[f'{nome}{L}']=lag(np.where(np.abs(cr)>0.15,np.sign(cr)*zx[:,None],0),1)
    # resto: la coppia meno quello che spiega il dollaro medio
    beta=pd.DataFrame(rh*dG[:,None]).rolling(1440,min_periods=480).mean().to_numpy()/((pd.Series(dG)**2).rolling(1440,min_periods=480).mean().to_numpy()[:,None]); beta=lag(beta,1)
    e=np.nan_to_num(rh-beta*dG[:,None]); ce=np.cumsum(e,0); se=np.sqrt(pd.DataFrame(e**2).rolling(480,min_periods=200).mean().to_numpy())
    for L in (4,12,24,72,240): o[f'resto{L}']=lag((ce-lag(ce,L))/(se*np.sqrt(L)),1)
    # movimento in mercato agitato o calmo
    ag=np.sqrt(pd.DataFrame(rh**2).rolling(48,min_periods=24).mean().to_numpy())/np.sqrt(pd.DataFrame(rh**2).rolling(1440,min_periods=480).mean().to_numpy()); ag=lag(ag,1)
    for L in (8,24,72): o[f'agit{L}']=np.where(ag>1.2,o[f'z{L}'],0); o[f'calmo{L}']=np.where(ag<0.85,o[f'z{L}'],0)
    return o
THR=(1.0,1.5,2.0,2.5)
def catalogo(segn,rng=None):
    R=[];C=[];nomi=[]
    for n_,S in segn.items():
        S=np.nan_to_num(S)
        for th in THR:
            o,c,cnt=calcola(S,th,pos_,GR,CO,OKB,GW,pidx,pst,HH)
            for h in range(24):
                for q in range(len(PN)):
                    if cnt[h,q]<200: continue
                    for i,H in enumerate(HH): 
                        if o[h,i,q].any(): R.append(o[h,i,q].astype(np.float16)); C.append(c[h,i,q].astype(np.float16)); nomi.append((n_,th,(h+17)%24,int(H),PN[q],int(cnt[h,q])))
    Ra=np.empty((len(R),G),np.float16); Ca=np.empty((len(R),G),np.float16)
    for i in range(len(R)): Ra[i]=R[i]; Ca[i]=C[i]; R[i]=None; C[i]=None
    return Ra,Ca,pd.DataFrame(nomi,columns='s thr ora H g n'.split())
def statistiche(R,C,nomi,anni=(2016,2017,2018,2019,2020)):
    """t del netto nel passato per ogni regola, per i due versi, prima di ogni anno"""
    o={}
    for a in anni:
        m=GY<a; n=m.sum(); o[(a,1)]=np.zeros(len(R)); o[(a,-1)]=np.zeros(len(R))
        for b in range(0,len(R),20000):
            r=R[b:b+20000][:,m].astype(np.float32); c=C[b:b+20000][:,m].astype(np.float32)
            for sg in (1,-1):
                x=sg*r-c; mu_=x.mean(1); sd_=x.std(1)+1e-9; o[(a,sg)][b:b+20000]=mu_/sd_*np.sqrt(n)
    return o
def scegli(st,R,C,nomi,a,K=50,tmin=2.5,cmax=0.5,filtro=None,pen=True):
    """le K regole migliori nel passato, non troppo simili fra loro"""
    Hh=nomi.H.to_numpy(); pe=np.sqrt(np.maximum(1,Hh/24)) if pen else 1
    t_=np.concatenate([st[(a,1)]/pe,st[(a,-1)]/pe]); seg=np.r_[np.ones(len(R)),-np.ones(len(R))]; ii=np.r_[np.arange(len(R)),np.arange(len(R))]
    if filtro is not None: t_=np.where(np.r_[filtro,filtro],t_,-9)
    ordi=np.argsort(-t_)[:4000]; m=GY<a; presi=[]; X=[]
    for q in ordi:
        if t_[q]<tmin or len(presi)>=K: break
        x=seg[q]*R[ii[q]][m].astype(float)-C[ii[q]][m].astype(float); x=(x-x.mean())/x.std()
        if X and (np.abs(np.array(X)@x)/len(x)).max()>cmax: continue
        X.append(x); presi.append((ii[q],int(seg[q]),t_[q]))
    return presi
def prova(R,C,nomi,K,tmin,cmax=0.5,filtro=None,st=None,stampa=True,anni=(2016,2017,2018,2019,2020)):
    st=st or statistiche(R,C,nomi); tot=[]; ris={}
    for a in anni:
        pr=scegli(st,R,C,nomi,a,K,tmin,cmax,filtro); m=GY==a
        if not pr: ris[a]=(0,0); tot.append(np.zeros(m.sum())); continue
        m0=GY<a; X=[]
        for i,sg,t_ in pr:
            x=sg*R[i].astype(float)-C[i].astype(float); X.append(x[m]/x[m0].std())
        x=np.mean(X,0); tot.append(x); ris[a]=(len(pr),round(float(x.mean()/x.std()*np.sqrt(260)),2))
    x=np.concatenate(tot); sh=x.mean()/x.std()*np.sqrt(260)
    if stampa: print(f'K {K} tmin {tmin} cmax {cmax}: Sharpe netto {sh:.2f}',ris)
    return sh,ris
if __name__=='__main__':
    # la stessa ricerca su segnali spostati nel tempo di un numero a caso di giorni (stessa ora, stessa forma, nessun legame vero)
    sg0=segnali(); rng=np.random.default_rng(82+int(sys.argv[1])); out=[]
    def temi(R,C,nomi):
        n=nomi.copy(); n['tipo']=n.s.str.replace(r'\d+','',regex=True); L=n.s.str.extract(r'(\d+)')[0].astype(int)
        n['Lb']=pd.cut(L,[0,4,8,24,80,500],labels=False); n['ob']=n.ora.map(lambda o:((o-17)%24)//3); n['Hb']=pd.cut(n.H,[0,8,24,72,240],labels=False); n['tb']=n.thr<=1.5; best=[]; tutti8=0
        for key,i in n.groupby(['tipo','g','Lb','ob','Hb','tb']).groups.items():
            i=i.to_numpy(); r=R[i].astype(np.float32).mean(0); c=C[i].astype(np.float32).mean(0)
            for s_ in (1,-1):
                x=s_*r-c; sd=x.std()
                if sd==0: continue
                t_=x.mean()/sd*np.sqrt(len(x)); best.append((t_,key,s_)); tutti8+= (t_>1) and min(x[GY==y].mean() for y in range(2013,2021))>0
        best.sort(key=lambda a:-a[0]); return best[:3],tutti8
    giorno_righe=np.where(k==0)[0]
    for prova_ in range(int(sys.argv[1]),int(sys.argv[2])):
        if prova_==0: S=sg0
        else:
            # sposto i giorni: ogni (giorno,ora) prende il segnale di un altro giorno, distante almeno 60 giorni, blocco unico circolare
            sh=5*int(rng.integers(12,G//5-12)); src=pos_[(np.arange(G)-sh)%G]; S={}
            ii=np.full(T,-1); g_,h_=np.where(pos_>=0); ii[pos_[g_,h_]]=src[g_,h_]
            flip=rng.choice([-1,1])
            S={a:np.where((ii>=0)[:,None],b[np.maximum(ii,0)],np.nan)*flip for a,b in sg0.items()}
        R,C,nomi=catalogo(S); st=statistiche(R,C,nomi); ris=[prova(R,C,nomi,K,1.5,st=st,stampa=False)[0] for K in (20,60)]; u=prova(R,C,nomi,30,1.5,st=st,stampa=False,filtro=(nomi.g=='usd7').to_numpy())
        b,n8=temi(R,C,nomi); print(prova_,'scelta nel passato Sh',[round(float(x),2) for x in ris],'usd7',round(float(u[0]),2),'| temi migliori t',[(round(float(a),2),key[0],key[1],s_) for a,key,s_ in b],'tutti 8 anni positivi e t>1:',n8,flush=True); del R,C,st
