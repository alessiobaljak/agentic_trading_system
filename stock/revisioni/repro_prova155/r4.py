from base import *
n=netto(); z=zeta(n); e=quote_v1(z)
def due(o,**k):
    d=conto(a_T0(o),*P1,**k); a,b=d,d.loc["2019":]
    f=lambda x: f"{100*ann(x.x):.2f} ({100*(ann(x.x)-ann(x.spy)):+.2f}) disc {100*dd(x.x):.2f}{'=' if abs(dd(x.x)-dd(x.spy))<1e-9 else ('+' if dd(x.x)>dd(x.spy) else '-')}{' SI' if ann(x.x)>ann(x.spy) and dd(x.x)>=dd(x.spy)-1e-9 else ' no'}"
    return f(a)+" | "+f(b)
def anni_att(o): s=o[(o.index>="2015-12-01")&(o.index<"2024-12-01")]; return f"[{(s<1).sum()}/{(s>1).sum()}]"
print("formato: annuo (contro SPY) discesa criterio, 2016-24 | 2019-24")
print("V1",due(e),anni_att(e))
print("-- soglia")
for s in (.3,.35,.4,.45,.5,.55,.6,.65,.7,.8,1.0): o=quote_v1(z,s,-s); print(f"soglia {s}",due(o),anni_att(o))
print("-- ampiezza (quota 1 -/+ k)")
for k in (.25,.4,.45,.5,.55,.6,.75,1.0): o=quote_v1(z,basso=1-k,alto=1+k); print(f"ampiezza {k}",due(o))
print("-- minimo di coppie / finestra mobile")
for w in (36,60,84):
    v=n.to_numpy(); zz=pd.Series([zeta(pd.Series(v[max(0,m-w):m+1],index=n.index[max(0,m-w):m+1]),minimo=min(w,m)).iloc[-1] for m in range(36,len(v))],index=n.index[36:]); print(f"stima sugli ultimi {w} mesi",due(quote_v1(zz)),anni_att(quote_v1(zz)))
print("-- giorno di lettura delle quote (0 = ultimo giorno, non eseguibile; -1 = regole)")
for g in (0,-1,-2,-3,-4,-6): o=quote_v1(zeta(netto(g))); print("giorno",g,due(o),anni_att(o))
print("-- ordine in ritardo di k sedute")
for r in (0,1,2,3,5,10): print("ritardo",r,due(e,ritardo=r))
print("-- fondi")
S0={**{s:1 for s in SU},**{s:-1 for s in GIU}}
for nome,seg in [("solo S&P",{"SSO":1,"SDS":-1}),("solo Nasdaq",{"QLD":1,"QID":-1}),("solo Dow",{"DDM":1,"DXD":-1})]+[(f"senza {s}",{k:v for k,v in S0.items() if k!=s}) for s in S0]+[("solo al rialzo",{s:1 for s in SU}),("solo al ribasso",{s:-1 for s in GIU})]:
    o=quote_v1(zeta(netto(segni=seg))); print(nome,due(o),anni_att(o))
print("-- costi")
for a,b in ((0,0),(2e-4,2e-4),(2e-4,5e-4),(5e-4,1e-3)): print("costi",a,b,due(e,cspy=a,csso=b))
print("-- senza attivazioni vicine alla soglia: rumore sulle quote. 2.000 volte z + errore di deviazione 0,10")
rng=np.random.default_rng(7); M=pd.read_pickle("/tmp/claude-0/s/783908924507/scratchpad/rev155/mesi.pkl")
def rend(m,q): return np.where(q<=1,q*m.spy.to_numpy()+(1-q)*m.c.to_numpy(),(2-q)*m.spy.to_numpy()+(q-1)*m.sso.to_numpy())
for k,m in (("2016-24",M["2016":"2024"]),("2019-24",M["2019":"2024"])):
    q0=quote_v1(m.z).to_numpy(); base=np.prod(1+m.spy)**(12/len(m))-1; u=[]
    for _ in range(2000):
        zz=m.z+rng.normal(0,.10,len(m)); u.append(np.prod(1+rend(m,quote_v1(zz).to_numpy()))**(12/len(m))-1-base)
    print(k,"aggiunta lorda mediana",round(100*np.median(u),2),"5-95%",np.round(100*np.quantile(u,[.05,.95]),2),"sopra SPY",np.mean(np.array(u)>0))
