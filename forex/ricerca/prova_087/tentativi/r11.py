# primo conto vero: euro-dollaro col flusso europeo a 42 giorni; controllo del motore
from lib import *
from r8 import *
from r10 import me,S
from forex.ricerca.prova_087 import motore as mo
from forex.ricerca import esame
g=ar.calendario()
def val(nome,w,**k):
    x=mo.conto(w,**k); y=x["serie"]; a=(1+y).groupby(y.index.year).prod()-1; eq=(1+y).cumprod(); n=esame.giorni_efficaci(y.to_numpy())
    print(f"{nome:36s} anno {100*(eq.iloc[-1]**(260/len(y))-1):5.1f} sh {esame.sharpe(y):5.2f} t {esame.sharpe(y)*(n/260)**.5:5.2f} disc {100*(eq/eq.cummax()-1).min():6.1f} mesi {esame.mesi_in_guadagno(y):3.0f} |"," ".join(f"{100*v:5.1f}" for v in a),f"| lordo {100*x['lordo'].sum().sum()/5:5.1f} spese {100*x['spese'].sum().sum()/5:4.1f} int {100*(x['interessi_pagati']+x['interessi_incassati']).sum().sum()/5:5.1f} op {len(x['operazioni'])} leva {x['leva_massima']:.1f}"); return x
if __name__=="__main__":
    sg=b.noti(S(me,42),g).clip(-2,2); v=rendv=b.rendimenti_valute()["EUR"].pct_change(fill_method=None).rolling(120,min_periods=60).std().shift(1).reindex(g).ffill()
    for so in (0,.2,.5): val(f"EURUSD flusso 42 soglia {so}",pd.DataFrame({"EURUSD":sg/v*0.10/260**.5/1.0}),soglia=so)
    x=val("EURUSD senza spese",pd.DataFrame({"EURUSD":sg/v*0.10/260**.5}),senza_spese=True)
