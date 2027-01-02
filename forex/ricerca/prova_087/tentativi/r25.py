from lab import *
from r18 import paniere
HH=(5,10,21,42,63,126); uk=lambda l:["uk_"+k for k in l.split()]
A20=EU+["EFNL","EIRL","EDEN","ENOR","EWUS","IEUR","IEUS"]; B13=uk("251900 253743 253740 253713 253741 251920 251873 253744 253745 251714 251715 251716 251750")
def tre(l):
    z=std(ZF[l].mean(axis=1)); d=std(zf(F[l].sum(axis=1),P[l].sum(axis=1))); k=np.sign(F[l].where(P[l]>0)); br=std(k.mean(axis=1)); return z,d,br
def prova(nome,s_): riga(nome,paniere(MH(s_,HH),{"EUR":1}))
if __name__=="__main__":
    ta=tre(A20); tb=[-x for x in tre(B13)]; tb5=[-x for x in tre(USA)]
    for n,t_ in (("A20",ta),("B13",tb),("B5",tb5)):
        for k,x in zip(("tipizzato","dollari","ampiezza"),t_): prova(f"{n} {k}",x)
        prova(f"{n} media dei tre",std(sum(x.fillna(0) for x in t_)))
    mA,mB,mB5=(std(sum(x.fillna(0) for x in t_)) for t_ in (ta,tb,tb5)); prova("A20+B13 medie",std(mA+mB.fillna(0))); prova("A20+B5 medie",std(mA+mB5.fillna(0)))
    # due gambe separate e poi sommate
    for n,hh in (("5-126",HH),("21-126",(21,42,63,126)),("5-21",(5,10,21)),("42-126",(42,63,126))):
        a_=paniere(MH(mA,hh),{"EUR":1}); c_=paniere(MH(mB,hh),{"EUR":1}); riga(f"somma A B finestre {n}",a_+c_.fillna(0))
    x=std(mA+mB.fillna(0)); 
    for v in ("EUR","SEK","GBP","CHF","NOK","CZK","PLN","HUF","DKK"): riga(f"A20+B13 su {v}",paniere(MH(x,HH),{v:1}))
