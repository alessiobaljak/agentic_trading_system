# controllo a mano: rifaccio da capo tre giorni, coppia per coppia, dai minuti grezzi, senza usare il motore
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.prova_087 import ricette as ri
x=ri.calcola(1); op=x["operazioni"]; g=ar.calendario(); coppie=list(x["lordo"].columns); M={c:ar.minuti(c) for c in coppie+["USDJPY"]}
def ny17(d): return (d+pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
def lon(d): return (d+pd.Timedelta(hours=8,minutes=5)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
usd={"AUDUSD":1,"NZDUSD":1}
def dollari(v,t,chiusura):
    if v=="USD": return 1.0
    c=v+"USD" if v+"USD" in M else "USD"+v; m=M[c]; p=m["c"][:t-pd.Timedelta(minutes=1)].iloc[-1] if chiusura else m["o"][t:].iloc[0]; return p if c.startswith(v) else 1/p
rng=np.random.default_rng(3); scelti=[pd.Timestamp("2017-06-28"),*[g[i] for i in rng.integers(100,len(g)-5,2)]]
for d in scelti:
    i=g.get_loc(d); ieri=g[i-1]; tot=0; righe=[]
    conto0=1.0
    for c in coppie:
        q_=op[(op.coppia==c)&(op.giorno<d)]; q0=0.0
        # quota di ieri dopo l'ultimo ordine, riportata alla chiusura di ieri: unita' tenute / conto alla chiusura
        if len(q_):
            u=q_.iloc[-1]; t0=lon(u.giorno); p0=M[c]["o"][t0:].iloc[0]; d0=dollari(c[3:],t0,False); eq=(1+x["serie"])[:ieri].prod(); k=g.get_loc(u.giorno); eq_prima=(1+x["serie"])[:g[k-1]].prod() if k else 1.0
            # conto al momento dell'ordine: conto della sera prima piu' il mosso fra la chiusura e le 8:05, meno le spese (dal motore: quota = valore / conto)
            unita=(u.quota_dopo,eq_prima,p0,d0); q0=unita
        oggi=op[(op.coppia==c)&(op.giorno==d)]; t8=lon(d); pc=M[c]["c"][:ny17(ieri)-pd.Timedelta(minutes=1)].iloc[-1]; p8=M[c]["o"][t8:].iloc[0]; ce=M[c]["c"][:ny17(d)-pd.Timedelta(minutes=1)].iloc[-1]
        if len(oggi):
            o=oggi.iloc[0]; costo=abs(o.cambio_quota)*spese.scarto(c)+(o.cambio_quota*spese.differenza(c,[t8])[0] if o.cambio_quota>0 else 0); nott=spese.notte(c,[d],int(np.sign(o.quota_dopo)) or 1)[0]
            righe.append((c,"compra" if o.cambio_quota>0 else "vende",round(costo*1e4,4),round(o.spesa*1e4,4),round(nott*1e4,3)))
        # guadagno dalla quota: motore contro mano, ricavando la quota alla sera di ieri dal guadagno notturno
        L=x["lordo"].loc[d,c]; qd=(oggi.iloc[0].quota_dopo if len(oggi) else np.nan); qp=(oggi.iloc[0].quota_dopo-oggi.iloc[0].cambio_quota if len(oggi) else np.nan)
        if len(oggi): mano=qp*(1-pc/p8)+qd*(ce/p8-1)*dollari(c[3:],ny17(d),True)/dollari(c[3:],t8,False); righe[-1]+=(round(L*1e4,3),round(mano*1e4,3))
    print(d.date(),"coppia, lato, spesa a mano, spesa del motore, notte; guadagno del motore e a mano (punti base del conto)")
    for r_ in righe: print("  ",*r_)
