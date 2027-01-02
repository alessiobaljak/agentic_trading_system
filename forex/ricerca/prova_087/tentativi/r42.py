# sensibilita' e controlli delle ricette congelate, con il motore vero
from conti import *
from forex.ricerca.prova_087 import ricette as ri, flussi as fl, impara as im
import sys
def num(y):
    eq=(1+y).cumprod(); n=esame.giorni_efficaci(y.to_numpy()); a=(1+y).groupby(y.index.year).prod()-1
    return [100*(eq.iloc[-1]**(260/len(y))-1),esame.sharpe(y),esame.sharpe(y)*(n/260)**.5,100*(eq/eq.cummax()-1).min(),esame.mesi_in_guadagno(y),*(100*a)]
ris=[]
def r_(nome,n=1,w=None,**k):
    k.setdefault("soglia",ri.SOGLIA); w=ri.voluto(n) if w is None else w; x=mo.conto(w,leva=ri.LEVA,**k); v=num(x["serie"]); ris.append((n,nome,*v,len(x["operazioni"]))); print(f"{n} {nome:44s}"," ".join(f"{z:6.2f}" for z in v[1:3]),"|"," ".join(f"{z:6.1f}" for z in [v[0],*v[3:]]),len(x["operazioni"]),flush=True); return x
if __name__=="__main__":
    print("ricetta, versione, sharpe, t | anno, discesa, mesi, 2016..2020, ordini")
    for n in (1,2,3):
        r_("come congelata",n); r_("senza spese",n,senza_spese=True); r_("differenza doppia",n,per_differenza=2.0); W=ri.voluto(n)
        for l in (1,2,5,10): r_(f"{l} giorni di ritardo in piu'",n,W.shift(l).fillna(0))
        for so in (0.0,.1,.2): r_(f"soglia {so}",n,soglia=so)
        for c in W.columns if n==1 else (): r_(f"senza {c}",n,W.drop(columns=c))
        for k_ in ("atlantico","incroci","cina") if n==2 else ():
            d=dict(ri.RICETTE[n][1]); d[k_]=0.0
            if k_=="atlantico": d["blocco"]=0.0
            if ri.RICETTE[n][1][k_]: r_(f"senza la gamba {k_}",n,ri.quote(**d))
        for nome,f_ in (("5-21",(5,10,21)),("21-63",(21,42,63)),("42-126",(42,63,126)),("42",(42,)),("3-250",(3,5,10,21,42,63,126,250))):
            o=s.somma; s.somma=lambda x,fi=f_: o(x,fi); im.FINESTRE=f_; r_(f"finestre {nome}",n); s.somma=o; im.FINESTRE=s.FINESTRE
        for t in (1.0,1.5,3.0) if n>1 else (): ri.TAGLIO=t; r_(f"taglio {t}",n); ri.TAGLIO=2.0
        for t in (60,250): ri.GIORNI_OSCILLAZIONE=t; r_(f"oscillazione {t} giorni",n); ri.GIORNI_OSCILLAZIONE=120
        for f_ in (.5,1.5): r_(f"grandezza x{f_}",n,W*f_)
        if n==1:
            for nome,v_,l in (("freno","FRENO",(1e4,3e4,3e5,1e6)),("giorni avanti","AVANTI",(5,10,42)),("addestrata dal","DAL",(2003,2008,2010))):
                pr_=getattr(im,v_)
                for z in l: setattr(im,v_,z); r_(f"{nome} {z:g}",n)
                setattr(im,v_,pr_)
            cp=dict(im.COPPIE); im.COPPIE={k:(a,c,t) for k,(a,c,t) in cp.items() if t!="C"}; r_("senza la Cina e le sue coppie",n); im.COPPIE={k:(a,c,"E" if t=="EA" else t) for k,(a,c,t) in cp.items()}; r_("senza i flussi dall'Europa",n); im.COPPIE=cp
        # al posto del flusso il rendimento passato della valuta, stesso programma
        o=s.tipico; q=s.giorni_di_borsa(); R1={v:np.log(pr.chiusure(c)**sg).reindex(q.union(pr.chiusure(c).index)).ffill().reindex(q).diff() for v,(c,sg) in b.CONTRO.items()}
        def falso(l):
            if l is s.EUROPA: return s._scala(s._scala(R1["EUR"]).clip(-4,4))
            if l is s.AMERICA: return R1["EUR"]*0
            if l is ri.CINA or l is im.CINA: return s._scala(s._scala((R1["AUD"]+R1["NZD"]+R1["CAD"])/3).clip(-4,4))
            return s._scala(s._scala(R1[next(v for v,x in s.PROPRI.items() if x is l)]).clip(-4,4))
        s.tipico=falso; wf=ri.voluto(n); s.tipico=o; r_("prezzo al posto del flusso",n,wf); r_("prezzo al posto del flusso, verso opposto",n,-wf)
    pd.DataFrame(ris,columns="ricetta versione anno sharpe t discesa mesi 2016 2017 2018 2019 2020 ordini".split()).round(3).to_csv("/home/user/agentic_trading_system/forex/ricerca/prova_087/sensibilita.csv",index=False)
