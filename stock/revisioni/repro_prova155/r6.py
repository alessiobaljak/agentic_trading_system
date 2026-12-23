"""Conto pratico da 10.000 $: SPY+SSO oppure SPY a debito; ordini prima della chiusura; quote intere o frazioni; dividendi nei contanti."""
from base import *
import base
z=zeta(netto()); e=quote_v1(z); ob=a_T0(e); uno={k:1.0 for k in ob}
b=pd.read_csv("/tmp/claude-0/s/783908924507/scratchpad/rev155/b5.csv",parse_dates=["g"]); assert b.g.max()<=FINE
CORTI={"2019-11-29","2024-11-29"}
def rapporti(minuti):
    r={}; manca=0
    for (g,s),x in b.groupby(["g","s"]):
        fine=pd.Timestamp("13:00" if str(g.date()) in CORTI else "16:00"); ora=(fine-pd.Timedelta(minutes=minuti)).strftime("%H:%M")
        y=x[x.ora==ora]; i=CAL.get_loc(g); c=P[s][i]
        if not len(y): manca+=1; continue
        p=y.o.iloc[0]; f=2.0**np.round(np.log2(p/c)); r[(i,s)]=p/f/c
    return r,manca
for m in (20,15,10,5):
    r,mm=rapporti(m); v=pd.Series(r); a=v.groupby(level=1); print("minuti prima",m,"mancanti",mm,"scarto assoluto medio, punti base",(1e4*(v-1).abs()).groupby(level=1).mean().round(1).to_dict(),"max",(1e4*(v-1).abs()).groupby(level=1).max().round(0).to_dict())
def riga(nome,d,s=None):
    o=[]
    for a in ("2016","2019"):
        x=d.loc[a:]; sp=(s.loc[a:].x if s is not None else x.spy); o.append(f"{100*ann(x.x):.2f} contro {100*ann(sp):.2f} ({100*(ann(x.x)-ann(sp)):+.2f}) disc {100*dd(x.x):.3f} contro {100*dd(sp):.3f} {'SI' if ann(x.x)>ann(sp) and dd(x.x)>=dd(sp)-1e-9 else 'no'}")
    print(f"{nome:58s}"," | ".join(o),f"finale {10000*np.prod(1+d.x):,.0f} contro {10000*np.prod(1+(s.x if s is not None else d.spy)):,.0f}; lordo max {d.lordo.max():.3f}, int {100*d.int.sum()/9:.2f}%/a")
r15,_=rapporti(15); r5,_=rapporti(5)
riga("regole (SPY+SSO, chiusura)",conto(ob,*P1))
riga("SPY+SSO ordini 15:45",conto(ob,*P1,rap=r15)); riga("SPY+SSO ordini 15:55",conto(ob,*P1,rap=r5))
base.CASH[:]=base.CASH   # contanti: Alpaca non paga interessi di base
C0=base.CASH.copy()
riga("SPY+SSO 15:45, dividendi nei contanti",conto(ob,*P1,rap=r15,div="c"))
riga("  come sopra contro SPY con dividendi nei contanti e 15:45",conto(ob,*P1,rap=r15,div="c"),conto(uno,*P1,rap=r15,div="c"))
base.CASH[:]=0
x=conto(ob,*P1,rap=r15,div="c"); base.CASH[:]=C0; x["c"]=conto(ob,*P1)["c"]; riga("  come sopra, contanti senza interessi",x)
base.CASH[:]=0
riga("  10.000 $, quote intere, contanti senza interessi",conto(ob,*P1,rap=r15,div="c",cap=10000,quote_intere=True))
base.CASH[:]=C0
print("-- SPY a debito (quota 1,5 = debito al 50% del conto)")
for t,g in ((.0675,0),(.0675,1),(.0525,1),(.0875,1)): riga(f"debito {t:.4f}, interessi da T+{g}, chiusura",conto(ob,*P1,modo="DEBITO",tasso=t,reg=g))
riga("debito 6,75% T+1, 15:45, dividendi nei contanti",conto(ob,*P1,modo="DEBITO",rap=r15,div="c"))
riga("  come sopra contro SPY tenuto senza riportare i pesi",conto(ob,*P1,modo="DEBITO",rap=r15,div="c"),conto({k:v for k,v in uno.items() if k==min(uno,key=lambda k:abs(k-CAL.searchsorted(pd.Timestamp('2016-01-01'))+1))},*P1,div="reinv"))
base.CASH[:]=0
y=conto(ob,*P1,modo="DEBITO",rap=r15,div="c",cap=10000,quote_intere=True); base.CASH[:]=C0; riga("  10.000 $, quote intere, contanti senza interessi",y)
print("peggior perdita di un mese a quota 1,5 (debito)",end=" ")
T=[i for i in FM if CAL[i]>=pd.Timestamp("2015-12-31")]
w=[]
for a,b_ in zip(T[:-1],T[1:]):
    if ob[a]==1.5: s=conto(ob,CAL[a+1],CAL[b_],modo="DEBITO"); w.append((round(100*(np.prod(1+s.x)-1),2),str(CAL[b_].date()),round(s.lordo.max(),3)))
print(sorted(w)[:3],"leva massima",max(k[2] for k in w))
m,q=min((P["SPY"][a+1:a+22].min()/P["SPY"][a]-1,CAL[a].date()) for a in range(len(CAL)-22)); print("peggior calo dello SPY in 21 sedute 2005-2024",round(100*m,1),q,"; con quota 1,5 capitale/posizioni diventa",round((1.5*(1+m)-.5)/(1.5*(1+m)),3),"(minimo 0,30); calo che porta al minimo",round(100*(1-.5/.7/1.5),1))
# ordini e giri
n_ord=sum(1 for a,b_ in zip(T[:-1],T[1:]) if ob[a]!=ob[b_]); print("cambi di quota fra T0 di 12/2015 e 12/2024:",n_ord)
