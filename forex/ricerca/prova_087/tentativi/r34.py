# la ricerca automatica: scelgo sul 2008-2015, guardo il 2016-2020; vero contro segnali spostati nel tempo
import warnings; warnings.filterwarnings("ignore")
from r21 import SG, Y, GR, T
import numpy as np, pandas as pd
a=SG.loc["2008":"2015"].index; c=SG.loc["2016":"2020"].index
Yv=Y*.006
def sharpe(S_,ix):
    s_,y=S_.loc[ix].to_numpy(),Yv.loc[ix].to_numpy(); n=len(y); m=s_.T@y/n; q=(s_**2).T@(y**2)/n; return m/np.sqrt(np.maximum(q-m*m,1e-15))*260**.5
def combina(S_,k,ix1=a,ix2=c):
    """i k casi migliori del primo periodo (un solo caso per gruppo di fondi), messi insieme a pari oscillazione"""
    p=sharpe(S_,ix1); s2=S_.to_numpy(); y=Yv.to_numpy(); presi=[]; usati=set()
    for i in np.argsort(-np.abs(p),axis=None):
        r_,t_=np.unravel_index(i,p.shape); g_=S_.columns[r_][0]
        if g_ in usati: continue
        usati.add(g_); presi.append((r_,t_,np.sign(p[r_,t_])))
        if len(presi)==k: break
    x=0
    for r_,t_,sg in presi: z=s2[:,r_]*y[:,t_]*sg; i1=SG.index.get_indexer(ix1); x=x+z/z[i1].std()
    x=pd.Series(x,index=SG.index); f=lambda ix: x.loc[ix].mean()/x.loc[ix].std()*260**.5
    return f(ix1),f(ix2),presi
if __name__=="__main__":
    for k in (1,3,5,10,20):
        u,v,pr=combina(SG,k); u2,v2,pr2=combina(SG,k,c,a); print(f"scelti {k:2d}: 2008-15 {u:5.2f} -> 2016-20 {v:5.2f} || scelti nel 2016-20 {u2:5.2f} -> 2008-15 {v2:5.2f}")
        if k==10: print([f"{' '.join(SG.columns[i])}>{Y.columns[j]}{int(s):+d}" for i,j,s in pr]); print([f"{' '.join(SG.columns[i])}>{Y.columns[j]}{int(s):+d}" for i,j,s in pr2])
    rng=np.random.default_rng(87); M={k:[] for k in (1,3,5,10,20)}
    for _ in range(100):
        z=pd.DataFrame(np.roll(SG.to_numpy(),rng.integers(260,len(SG)-260),axis=0),index=SG.index,columns=SG.columns)
        for k in M: u,v,_p=combina(z,k); M[k].append((u,v))
    for k in M: q=np.array(M[k]); print(f"mescolati, scelti {k:2d}: primo periodo {q[:,0].mean():.2f} (95%: {np.percentile(q[:,0],95):.2f}) secondo periodo media {q[:,1].mean():.2f} (95%: {np.percentile(q[:,1],95):.2f})")
