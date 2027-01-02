# quanto dura l'effetto: portafoglio dollaro-neutro sui ranghi dei flussi, per finestra e per ritardo
from lib import *
from forex.ricerca.prova_087 import segnali as s
f,p=s.per_valuta(); r,_=R(); rb,_=RB(); rb=rb.loc["2003":]
def prova(sig,r,cols,nome):
    sg=b.noti(sig[cols],r.index)
    if "EUR" in cols and "DKK" in cols: pass
    w=xs(sg.where(sg.notna()))
    out=[]
    for k in (0,1,2,3,4,7,10,15,20,30,40,60): out.append(sh((w.shift(k)*r[cols]).sum(axis=1)))
    print(nome,[round(x,2) for x in out])
for nome,cols in (("G9",G9),("V16",V16),("G9 senza NOK NZD",[c for c in G9 if c not in("NOK","NZD")])):
    cols=[c for c in cols if c in f.columns]
    for h in (1,3,5,10,21,63,126,250):
        sig=s.rapporto(f,p,h)
        prova(sig,r.loc["2016":"2020"],cols,f"{nome} h{h} 2016-20")
        prova(sig,rb.loc["2013":"2015"],cols,f"{nome} h{h} 2013-15 BCE")
        prova(sig,rb.loc["2003":"2012"],cols,f"{nome} h{h} 2003-12 BCE")
