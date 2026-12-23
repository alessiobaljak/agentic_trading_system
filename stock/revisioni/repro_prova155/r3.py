from base import *
from scipy import stats
z=zeta(netto()); e=quote_v1(z); d=conto(a_T0(e),*P1)
# mesi di tenuta: da T0(m) a T0(m+1): rendimenti di SPY, SSO, contanti
T0=[i for i in FM if CAL[i]>=pd.Timestamp("2009-12-01")]
cs=np.cumprod(1+np.nan_to_num(TR["SPY"])); cl=np.cumprod(1+np.nan_to_num(TR["SSO"])); cc=np.cumprod(1+CASH)
per={CAL[i].to_period("M"):i for i in FM}
righe=[]
for a,b in zip(T0[:-1],T0[1:]):
    p=CAL[a].to_period("M"); zz=z[z.index.to_period("M")==p].iloc[0]; ee=e[e.index.to_period("M")==p].iloc[0]
    righe.append((CAL[b].to_period("M"),zz,ee,cs[b]/cs[a]-1,cl[b]/cl[a]-1,cc[b]/cc[a]-1))
M=pd.DataFrame(righe,columns=["mese","z","e","spy","sso","c"]).set_index("mese")
def rend(m,q): return np.where(q<=1,q*m.spy+(1-q)*m.c,(2-q)*m.spy+(q-1)*m.sso)
M["v1"]=rend(M,M.e.to_numpy()); M["piu"]=M.v1-M.spy; M["log"]=np.log1p(M.v1)-np.log1p(M.spy)
S={"2010-15":M["2010":"2015"],"2016-24":M["2016":"2024"],"2019-24":M["2019":"2024"],"2016-18":M["2016":"2018"],"2021-24":M["2021":"2024"],"2010-24":M["2010":"2024"]}
print("mesi attivi 2016-24 (mese di tenuta, z, quota, SPY %, aggiunta lorda in punti)")
print(M["2016":"2024"][M["2016":"2024"].e!=1].assign(z=lambda x:x.z.round(2),spy=lambda x:(100*x.spy).round(2),piu=lambda x:(100*x.piu).round(2))[["z","e","spy","piu"]].to_string())
for k,m in S.items():
    a=m.piu; n=len(m)/12; act=m[m.e!=1]
    s=a.sort_values(ascending=False)
    # aggiunta oltre l'esposizione media: quota media tenuta fissa
    qm=m.e.mean(); fis=rend(m,np.full(len(m),qm)); tim=m.v1-fis
    g=stats.linregress(m.z,m.spy)
    print(f"{k}: mesi {len(m)} attivi {len(act)} (0,5: {(m.e==.5).sum()}, 1,5: {(m.e==1.5).sum()}) aggiunta annua {100*a.mean()*12:.2f} punti, t {a.mean()/a.std(ddof=1)*np.sqrt(len(a)):.2f} | mesi attivi in guadagno {(act.piu>0).sum()} su {len(act)} | quota media {qm:.3f} fissa darebbe {100*(fis-m.spy).mean()*12:.2f}; scelta dei mesi {100*tim.mean()*12:.2f} t {tim.mean()/tim.std(ddof=1)*np.sqrt(len(tim)):.2f} | regressione spy su z: {100*g.slope:.2f}% per dev, t {g.slope/g.stderr:.2f} | senza 1,2,3 mesi migliori {[round(100*(a.sum()-s.iloc[:j].sum())/n,2) for j in (1,2,3)]}, senza 1,2,3 peggiori {[round(100*(a.sum()-s.iloc[-j:].sum())/n,2) for j in (1,2,3)]}")
    for q in (0.5,1.0,1.5):
        x=m.spy[m.e==q]; print(f"    quota {q}: SPY medio del mese dopo {100*x.mean():.2f}% su {len(x)} mesi",end="")
    print()
M.to_pickle("/tmp/claude-0/s/783908924507/scratchpad/rev155/mesi.pkl")
# permutazioni veloci sui mesi (senza costi e con costi stimati): V1 vero contro 20.000 rimescolamenti, spostamenti circolari
rng=np.random.default_rng(1555)
def costi(q):
    ws=np.where(q<=1,q,2-q); wl=np.maximum(q-1,0); ds=np.abs(np.diff(ws,prepend=1.0)); dl=np.abs(np.diff(wl,prepend=0.0)); return ds*2e-4+dl*5e-4+(ds+dl)/2*SEC
def an(m,q): return np.prod(1+rend(m,q)-costi(q))**(12/len(m))-1
for k in ("2010-15","2016-24","2019-24","2010-24"):
    m=S[k]; q=m.e.to_numpy(); v=an(m,q); u=np.array([an(m,rng.permutation(q)) for _ in range(20000)]); c=np.array([an(m,np.roll(q,j)) for j in range(1,len(q))])
    spy=np.prod(1+m.spy)**(12/len(m))-1
    print(f"{k}: V1 mensile {100*v:.2f} SPY {100*spy:.2f}; rimescolati mediana {100*np.median(u):.2f}, 95° {100*np.quantile(u,.95):.2f}; percentile {100*(u<v).mean():.1f}; spostamenti {100*(c<v).mean():.0f}; quota di rimescolati sopra lo SPY {100*(u>spy).mean():.0f}%")
