from conti import *
from forex.ricerca.prova_087 import ricette as ri
def val(nome,w,**k):
    k.setdefault("soglia",.1); x=mo.conto(w,**k); y=x["serie"]; a=(1+y).groupby(y.index.year).prod()-1; eq=(1+y).cumprod(); n=esame.giorni_efficaci(y.to_numpy())
    print(f"{nome:26s} anno {100*(eq.iloc[-1]**(260/len(y))-1):5.1f} sh {esame.sharpe(y):5.2f} t {esame.sharpe(y)*(n/260)**.5:5.2f} vol {y.std()*260**.5*100:4.1f} disc {100*(eq/eq.cummax()-1).min():6.1f} mesi {esame.mesi_in_guadagno(y):3.0f} |"," ".join(f"{100*v:5.1f}" for v in a),f"| lordo {100*x['lordo'].sum().sum()/5:5.1f} spese {100*x['spese'].sum().sum()/5:4.1f} int {100*(x['interessi_pagati']+x['interessi_incassati']).sum().sum()/5:5.1f} op {len(x['operazioni'])} leva {x['leva_massima']:.1f}"); return x
if __name__=="__main__":
    for n,w in (("T",(1,0,0)),("R",(0,1,0)),("C",(0,0,1)),("T+R",(.65,.65,0)),("T+R+C",(.5,.5,.5)),("T+R+.5C",(.6,.6,.3)),("T+R+C piccolo",(.3,.3,.3)),("T+R+C grande",(.8,.8,.8))): val(n,ri.quote(*w))
    for so in (0,.05,.2,.3): val(f"T+R+C soglia {so}",ri.quote(.5,.5,.5),soglia=so)
