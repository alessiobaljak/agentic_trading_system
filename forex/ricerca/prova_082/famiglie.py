"""Prova 82, ricerca: 189 famiglie (tipo di segnale, gruppo, durata); ogni anno si prendono le 15 regole migliori degli anni prima e si guarda l'anno dopo. Con un seme i segnali sono spostati nel tempo.
  PYTHONPATH=. python3 -m forex.ricerca.prova_082.famiglie SEME"""
import sys
from forex.ricerca.prova_082.catalogo import *
SE=int(sys.argv[1]); sg=segnali()
if SE:
    rng=np.random.default_rng(1000+SE); sh_=5*int(rng.integers(12,G//5-12)); src=pos_[(np.arange(G)-sh_)%G]; ii=np.full(T,-1); g_,h_=np.where(pos_>=0); ii[pos_[g_,h_]]=src[g_,h_]; fl=rng.choice([-1,1]); sg={a:np.where((ii>=0)[:,None],b[np.maximum(ii,0)],np.nan)*fl for a,b in sg.items()}
R,C,nomi=catalogo(sg); st=statistiche(R,C,nomi); nomi['tipo']=nomi.s.str.replace(r'\d+','',regex=True); pe=np.sqrt(np.maximum(1,nomi.H.to_numpy()/24)); hb=np.where(nomi.H<=8,'corta',np.where(nomi.H<=48,'media','lunga')); ris=[]
for (ti,g,h_),i in nomi.groupby([nomi.tipo,nomi.g,hb]).groups.items():
    i=np.asarray(i); tot=[];yy=[]
    for a in range(2016,2021):
        t1=st[(a,1)][i]/pe[i]; t2=st[(a,-1)][i]/pe[i]; tt=np.r_[t1,t2]; o=np.argsort(-tt)[:15]; m=GY<a; te=GY==a; X=[]
        for q in o:
            if tt[q]<=0: break
            k_=i[q%len(i)]; s_=1 if q<len(i) else -1; x=s_*R[k_].astype(float)-C[k_].astype(float); X.append(x[te]/x[m].std())
        x=np.mean(X,0) if X else np.zeros(te.sum()); tot.append(x); yy.append(round(float(x.mean()/(x.std()+1e-9)*16.1),1))
    x=np.concatenate(tot); ris.append((ti,g,h_,float(x.mean()/(x.std()+1e-9)*16.1),yy))
ris.sort(key=lambda a:-a[3]); v=np.array([a[3] for a in ris]); print('seme',SE,'famiglie',len(ris),'media',round(v.mean(),2),'massimo',round(v.max(),2),'oltre 0,5:',int((v>.5).sum()),'oltre 0,8:',int((v>.8).sum())); 
for a in ris[:10 if not SE else 3]: print('   ',a[0],a[1],a[2],round(a[3],2),a[4])
