from conti import *
from forex.ricerca.prova_087 import ricette as ri, impara as im
from r42 import num
def r_(nome,w,**k):
    k.setdefault("soglia",ri.SOGLIA); x=mo.conto(w,leva=ri.LEVA,**k); v=num(x["serie"]); m=w.abs().sum(axis=1); print(f"{nome:40s}"," ".join(f"{z:6.2f}" for z in v[1:3]),"|"," ".join(f"{z:6.1f}" for z in [v[0],*v[3:]]),f"| vol {x['serie'].std()*260**.5*100:.1f} leva media {m.mean():.2f} oltre 5: {100*(m>5).mean():.0f}% ordini {len(x['operazioni'])}",flush=True); return x
if __name__=="__main__":
    W1=ri.quote(**ri.RICETTE[1]); a=r_("ricetta 1",W1)["serie"]
    for sc in (.10,.13,.16,.2): W=ri.quote_imparate(sc); x=r_(f"imparata scala {sc}",W)["serie"]
    W=ri.quote_imparate(.16); x=r_("imparata .16",W)["serie"]; print("legame con ricetta 1",round(x.corr(a),2))
    for z,n in ((a,"ricetta 1"),(x,"imparata")):
        q=z.copy(); q[(q.index>="2020-02-20")&(q.index<="2020-04-10")]=0; m=(1+z).groupby([z.index.year,z.index.month]).prod()-1; print(n,"senza 20 feb-10 apr 2020: sharpe",round(esame.sharpe(q),2),"2020",round(100*((1+q["2020"]).prod()-1),1),"| mese migliore",round(100*m.max(),1),"peggiore",round(100*m.min(),1),"| semestri",[round(100*v,1) for v in ((1+z).groupby([z.index.year,(z.index.month-1)//6]).prod()-1)])
    r_("meta' ricetta 1 e meta' imparata",.5*W1+.5*W)
    for f in (3e4,3e5): im.FRENO=f; r_(f"imparata freno {f:.0e}",ri.quote_imparate(.16)); im.FRENO=1e5
    for f in (10,42): im.AVANTI=f; r_(f"imparata {f} giorni avanti",ri.quote_imparate(.16)); im.AVANTI=21
