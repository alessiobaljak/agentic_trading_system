"""Ricontrollo del 2 gennaio 2027 (`../2027-01-02-demo2-boxx.md`, sezione «Ricontrollo»): quattro parti piene, fondo diviso, prezzi assurdi, ordine incastrato che si riempie. Nessuna rete.
    python3 -W ignore stock/revisioni/repro_demo2_boxx/casi_2.py"""
from finto import *
E.aspetta.__defaults__ = (lambda x: None,)
g0=E.giro
def giro(*a, **k):
    k.setdefault("dormi", lambda x: None); return g0(*a, **k)
V.principale.__defaults__ = tuple(giro if x is g0 else x for x in V.principale.__defaults__)
L,M,ME,V8,LU,U="2027-01-04","2027-01-05","2027-01-06","2027-01-08","2027-01-11","2027-01-25"
F={"20-vigilia":{"quote":0.0,"contanti":10.0,"fermi":82.3}}
def fuori(**k): return Mondo(parti=F,pos={"BOXX":"82.3"},stato={"giri":{"2027-01-06":{},"2027-01-07":{}},"interessi_fino_al":"2027-01-07","ultimi_prezzi":{"BOXX":{"prezzo":119.7,"del":"2027-01-07"}},**k})
def fai(nome,m,giri):
    print("===",nome)
    for g,o in giri: m.riassunto(m.giro(g,o),nome.split()[0])
A,B="15:33:00","15:43:00"
q={"quote":27.0,"contanti":-9700.0}; P={"50-VIX9D":q,"56-incertezza":q,"96-volatilità":q}
m=Mondo(parti=P); m.s.come[(L,"SPY")]=("parziale_chiuso",0.4); print("=== R1 quattro parti piene, vendita al 40% e chiusa"); m.riassunto(m.giro(L,A),"R1"); print({k[:2]:(round(v["quote"],4),round(v["contanti"],2)) for k,v in m.stato()["parti"].items()}); m.riassunto(m.giro(M,A),"R1"); print({k[:2]:(round(v["quote"],4),round(v["contanti"],2)) for k,v in m.stato()["parti"].items()})
m=Mondo(parti=P); m.s.come[(L,"SPY")]=("parziale_aperto",0.4); m.giro(L,A); m.s.fine_giorno("expired"); print("=== R2 quattro parti, scade a meta'; il giorno dopo il prezzo dello SPY e' vecchio"); m.s.ore_prezzi={"SPY":"15:00:00"}; m.riassunto(m.giro(M,B),"R2"); m.s.ore_prezzi={}; m.riassunto(m.giro(ME,A),"R2")
m=fuori(); m.s.ore_prezzi={"BOXX":"10:00:00"}; fai("N2 entrata, BOXX vecchio",m,[(V8,A)])
m=fuori(); m.s.senza_prezzo={"BOXX"}; fai("N3 entrata, BOXX senza prezzo",m,[(V8,A),(V8,B)])
m=Mondo(); m.s.senza_prezzo={"BOXX"}; fai("B2 lunedi', BOXX senza prezzo",m,[(L,A),(L,B),(M,A)])
m=Mondo(); m.s.senza_prezzo={"IEF"}; fai("K IEF senza prezzo",m,[(L,A)])
m=fuori(); m.s.pos["BOXX"]=Decimal("164.6"); m.s.prezzi["BOXX"]=59.85; fai("S BOXX diviso in due alla vigilia",m,[(V8,A),(V8,B),(LU,B),(U,B)])
m=fuori(); m.s.come[(V8,"BOXX")]="rifiuta"; m.s.come[(LU,"BOXX")]="rifiuta"; fai("N vendita di BOXX rifiutata",m,[(V8,A),(LU,A),(U,A)])
for x in (1197.0,11.97,122.5): 
    m=fuori(); m.s.prezzi["BOXX"]=x; r=m.giro(V8,B); print("=== prezzo BOXX",x,r, "SPY in $",round(float(m.s.pos["SPY"])*723))
m=Mondo(); m.s.come[(L,"BOXX")]=("parziale_aperto",0.4); m.giro(L,A); print("=== T BOXX comprato in parte, incastrato; entrata; poi si riempie"); m.riassunto(m.giro(V8,B),"T"); m.s.fine_giorno("filled"); m.riassunto(m.giro(LU,A),"T"); m.riassunto(m.giro("2027-01-12",A),"T")
