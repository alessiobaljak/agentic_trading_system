from conti import *
from forex.ricerca.prova_087 import ricette as ri
o=s.tipico; base_={id(l):o(l) for l in (s.EUROPA,s.AMERICA,ri.CINA,*s.PROPRI.values())}; rng=np.random.default_rng(87); q=[]
vero=[esame.sharpe(ri.calcola(n)["serie"]) for n in (1,2)]
for i in range(200):
    k=int(rng.integers(250,1750)); 
    def f(l):
        x=base_[id(l)]; y=x["2013":]; z=x.copy(); z["2013":]=np.roll(y.to_numpy(),k); return z
    s.tipico=f
    for n in (1,2):
        y=ri.calcola(n)["serie"]; a=(1+y).groupby(y.index.year).prod()-1; q.append((n,k,esame.sharpe(y),int((a>0).sum()),a.min(),(1+y).prod()**(260/len(y))-1))
s.tipico=o; d=pd.DataFrame(q,columns="ricetta giri sharpe anni_su peggiore anno".split()); d.round(4).to_csv("/home/user/agentic_trading_system/forex/ricerca/prova_087/segnali_mescolati.csv",index=False)
for n in (1,2):
    e=d[d.ricetta==n]; print(n,"vero",round(vero[n-1],2),"mescolati media",e.sharpe.mean().round(2),"95%",e.sharpe.quantile(.95).round(2),"massimo",e.sharpe.max().round(2),"quota sopra il vero",(e.sharpe>=vero[n-1]).mean(),"cinque anni su cinque",(e.anni_su==5).mean(),"rendimento medio",(100*e.anno.mean()).round(1))
