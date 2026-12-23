from base import *
import csv
r=list(csv.DictReader(open(R/"prova_155/varianti.csv"))); n=len(r)//2
k=[i for i in range(n) if r[i]["criterio_proprietario"]!=r[i+n]["criterio_proprietario"]]
print("righe cambiate",len(k),"su",n,"; discesa uguale allo SPY in tutte:",all(r[i]["discesa"]==r[i]["discesa_spy"] for i in k),"; altre colonne numeriche cambiate:",sum(r[i][c]!=r[i+n][c] for i in range(n) for c in r[0] if c not in("ora_utc","note","criterio_proprietario","esito")))
print("primo giro, stessa discesa: V1 2016-24",r[0]["criterio_proprietario"],"V1 2019-24",r[1]["criterio_proprietario"])
pari=[i for i in range(n) if r[i]["discesa"]==r[i]["discesa_spy"]]; print("righe con discesa pari",len(pari),"di cui 'no' nel primo giro pur rendendo di piu'",sum(r[i]["criterio_proprietario"]=="False" and float(r[i]["annuo_conto"])>float(r[i]["annuo_spy"]) for i in pari))
M=pd.read_pickle("/tmp/claude-0/s/783908924507/scratchpad/rev155/mesi.pkl")
def rend(m,q): return np.where(q<=1,q*m.spy.to_numpy()+(1-q)*m.c.to_numpy(),(2-q)*m.spy.to_numpy()+(q-1)*m.sso.to_numpy())
g=np.log1p(M.v1)-np.log1p(M.spy); rng=np.random.default_rng(3)
for L in (21,):
    m=M["2016":"2024"]; w=[g["2016":"2024"].iloc[i:i+L].sum() for i in range(len(m)-L+1)]; att=[(m.e.iloc[i:i+L]!=1).sum() for i in range(len(m)-L+1)]
    print(f"finestre di {L} mesi 2016-24: V1 sopra lo SPY {np.mean(np.array(w)>0):.2f}; mesi attivi in media {np.mean(att):.1f}, da {min(att)} a {max(att)}")
    q=m.e.to_numpy(); u=[]
    for _ in range(4000):
        p=rng.permutation(q)[:L]; j=rng.integers(0,len(m)-L); mm=m.iloc[j:j+L]; u.append(np.log1p(rend(mm,p)).sum()-np.log1p(mm.spy).sum())
    u=np.array(u); print("   quote a caso: sopra",(u>1e-9).mean(),"pari",(abs(u)<=1e-9).mean())
for k,a in (("2016-24",M["2016":"2024"].piu),("2019-24",M["2019":"2024"].piu)): t=a.mean()/a.std(ddof=1)*np.sqrt(len(a)); print(k,"anni per arrivare a t 2 con lo stesso vantaggio",round(len(a)/12*(2/t)**2))
z=zeta(netto()); s=[]
for so in (.40,.45,.50,.55,.60): d=conto(a_T0(quote_v1(z,so,-so)),*P1); s.append((so,round(100*(ann(d.x)-ann(d.spy)),2),round(100*(ann(d.loc['2019':].x)-ann(d.loc['2019':].spy)),2)))
print(s,"media",np.mean([x[1] for x in s]).round(2),np.mean([x[2] for x in s]).round(2))
v=z["2015-12":"2024-11"]; print("mesi con |z| fra 0,45 e 0,55:",int(((v.abs()>.45)&(v.abs()<.55)).sum()),"fra 0,40 e 0,60:",int(((v.abs()>.40)&(v.abs()<.60)).sum()),"su attivi",int((v.abs()>.5).sum()))
print("mesi fra 0,45 e 0,5 esclusi:",[(str(i.date()),round(x,2),round(100*M.spy.get(i.to_period('M')+1),1)) for i,x in v.items() if .4<abs(x)<=.5])
x=conto(a_T0(quote_v1(z)),*P1)
for c in (0,1,3,5,8,10): d=conto(a_T0(quote_v1(z)),*P1,cspy=2e-4*c,csso=5e-4*c); print("costi x",c,round(100*(ann(d.x)-ann(d.spy)),2),round(100*(ann(d.loc['2019':].x)-ann(d.loc['2019':].spy)),2),end=" ; ")
print()
for nome,(a,b) in {"2016-24":P1,"2019-24":P2}.items():
    y=x.loc[a:b]; f=~((y.index>="2020-03-01")&(y.index<="2020-04-30")); print("senza mar-apr 2020",nome,[round(100*v,2) for v in (ann(y.x[f]),ann(y.spy[f]),dd(y.x[f]),dd(y.spy[f]))])
import json; print("155 in aperture:", "155" in json.loads((R/"aperture.json").read_text()))
