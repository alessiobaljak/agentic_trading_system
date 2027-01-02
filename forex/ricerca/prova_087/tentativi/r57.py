# ricetta che impara su flussi spostati nel tempo: stesso addestramento, segni liberi, tutte le spese
from conti import *
from forex.ricerca.prova_087 import ricette as ri, impara as im
o=s.tipico; gr=(s.EUROPA,s.AMERICA,im.CINA,ri.CINA,*s.PROPRI.values()); base_={id(l):o(l) for l in gr}; rng=np.random.default_rng(87); q=[]
vero=[esame.sharpe(ri.calcola(n)["serie"]) for n in (1,2,3)]
for i in range(200):
    k=int(rng.integers(250,3500))
    def f(l):
        x=base_[id(l)]; z=x.copy(); z["2006":]=np.roll(x["2006":].to_numpy(),k); return z
    s.tipico=f
    for n in (1,2,3): y=ri.calcola(n)["serie"]; a=(1+y).groupby(y.index.year).prod()-1; q.append((n,k,esame.sharpe(y),int((a>0).sum()),a.min(),(1+y).prod()**(260/len(y))-1))
    if i%50==49: print(i+1,flush=True)
s.tipico=o; d=pd.DataFrame(q,columns="ricetta giri sharpe anni_su peggiore anno".split()); d.round(4).to_csv("/home/user/agentic_trading_system/forex/ricerca/prova_087/segnali_mescolati.csv",index=False)
for n in (1,2,3):
    e=d[d.ricetta==n]; print(n,"vero",round(vero[n-1],2),"mescolati media",e.sharpe.mean().round(2),"95%",e.sharpe.quantile(.95).round(2),"massimo",e.sharpe.max().round(2),"quota sopra il vero",(e.sharpe>=vero[n-1]).mean(),"cinque anni su cinque",(e.anni_su==5).mean(),"rendimento medio",(100*e.anno.mean()).round(1))
