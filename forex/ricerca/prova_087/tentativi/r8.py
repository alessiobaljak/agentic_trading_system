# somma dei flussi giornalieri tipizzati e tagliati: finestre, valute, pesi per oscillazione
from lib import *
from forex.ricerca.prova_087 import segnali as s
F,P=b.dollari_e_patrimonio(); f,p=s.per_valuta(); r,_=R(); rb,pb=RB()
def zflu(F_,P_,clip=4,n=500): x=F_/P_; return (x/x.rolling(n,min_periods=120).std()).clip(-clip,clip)
Z=zflu(f,p)
def pos(sg,rr):
    """posizioni a oscillazione uguale: segnale / oscillazione della valuta"""
    v=rr.rolling(120,min_periods=40).std().shift(2).bfill(); return (sg/v[sg.columns]*0.01).fillna(0)
def riga(nome,sig,cols,dem=False,tetto=2.0):
    o=[]; cols=[c for c in cols if c in sig]
    for rr in (rb.loc["2003":"2015"],r.loc["2016":"2020"]):
        k=b.noti(sig[cols],rr.index).clip(-tetto,tetto); k=k.sub(k.mean(axis=1),axis=0) if dem else k; w=pos(k,rr); o.append((w*rr[cols]).sum(axis=1)/len(cols)); wf=w
    ann=pd.concat([anni(x) for x in o]); g=(wf.diff().abs().sum(axis=1)/wf.abs().sum(axis=1).mean()).mean()*260
    print(f"{nome:28s} 03-15 {sh(o[0]):5.2f} 16-20 {sh(o[1]):5.2f} |"," ".join(f"{v:5.1f}" for v in ann),f"| giri/anno {g:.0f}"); return o[1]
if __name__=="__main__":
    print(" "*54+"|"," ".join(f"{y%100:5d}" for y in range(2003,2021)))
    for h in (5,10,21,42,63,90,126,190,250):
        S=Z.rolling(h,min_periods=h//2).sum()/h**.5/1.5; riga(f"TS G9 {h}",S,G9); riga(f"XS G9 {h}",S,G9,True)
    for h in (63,90,126):
        S=Z.rolling(h,min_periods=h//2).sum()/h**.5/1.5; riga(f"TS EUR GBP AUD CHF SEK CAD {h}",S,"EUR GBP AUD CHF SEK CAD".split()); riga(f"TS EUR {h}",S,["EUR"]); riga(f"TS V16 {h}",S,V16); riga(f"XS V16 {h}",S,V16,True)
