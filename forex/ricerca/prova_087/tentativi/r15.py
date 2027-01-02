from lib import *
from r8 import *
from r10 import me,m10,S,ZF,EU
from r13 import rel
from r14 import MH,std
usa=["uk_"+k for k in ("251900","253743","253740","253744","253745")]; B=-std(ZF[usa].mean(axis=1)); A=me
def som(nome,l,pr_=True):
    """somma a pari oscillazione di serie (lista di [03-15, 16-20])"""
    o=[]
    for i in (0,1):
        d=pd.concat([x[i] for x in l],axis=1).fillna(0); d=d/d.rolling(500,min_periods=60).std().shift(1).bfill(); o.append(d.mean(axis=1))
    if pr_: print(f"{nome:34s} 03-15 {sh(o[0]):5.2f} 16-20 {sh(o[1]):5.2f} |"," ".join(f"{v:5.1f}" for v in pd.concat([anni(x) for x in o]))); 
    return o
if __name__=="__main__":
    import io,contextlib
    def q(*a):
        with contextlib.redirect_stdout(io.StringIO()): return rel("x",*a)
    a=q(MH(A),["EUR"],[]); b_=q(MH(B),["EUR"],[]); ab=q(MH(std(A+B)),["EUR"],[])
    print("legame A B", round(pd.concat([a[1],b_[1]],axis=1).corr().iloc[0,1],2), "segnali", round(MH(A).corr(MH(B)),2))
    som("A",[a]); som("B",[b_]); som("A+B segnale",[ab]); som("A e B sommati",[a,b_])
    c={v:q(MH(std(ZF[l].mean(axis=1))-A),[v],["EUR"]) for v,l in {"AUD":["EWA"],"CAD":["EWC"],"JPY":["EWJ","SCJ"],"CHF":["EWL"],"MXN":["EWW"],"SGD":["EWS"]}.items()}
    C4=som("C: AUD CAD JPY CHF contro EUR",[c[k] for k in ("AUD","CAD","JPY","CHF")]); C6=som("C6",list(c.values()))
    som("A+B e C4",[ab,C4]); 
    eu=q(MH(std(A+B)),["EUR","GBP","SEK","CHF","NOK"],[]); som("A+B su 5 europee",[eu]); gb=q(MH(std(A+B)),["GBP","SEK","CHF","NOK"],[]); som("A+B altre 4",[gb])
    for v in "EUR GBP SEK CHF NOK PLN HUF CZK AUD CAD JPY NZD SGD MXN".split(): som(f"A+B -> {v}",[q(MH(std(A+B)),[v],[])])
    for v in "JPY CHF GBP AUD CAD NZD SEK NOK PLN HUF CZK".split(): som(f"A+B -> EUR/{v}",[q(MH(std(A+B)),["EUR"],[v])])
    for h in (5,10,21,42,63,90,126,190,250): som(f"A+B EUR/USD finestra {h}",[q(S(std(A+B),h),["EUR"],[])])
    T=std(ZF[["TLT","IEF","SHY"]].mean(axis=1))
