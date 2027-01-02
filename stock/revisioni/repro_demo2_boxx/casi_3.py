"""Ricontrollo del 2 gennaio 2027 (`../2027-01-02-demo2-boxx.md`, sezione «Ricontrollo»): rete giu' e giro ucciso a meta', stati rovinati, tre anni 2027 con guasti a caso. Nessuna rete.
    python3 -W ignore stock/revisioni/repro_demo2_boxx/casi_3.py"""
from finto import *
import finto
E.aspetta.__defaults__ = (lambda x: None,)
g0=E.giro
def giro(*a, **k):
    k.setdefault("dormi", lambda x: None); return g0(*a, **k)
V.principale.__defaults__ = tuple(giro if x is g0 else x for x in V.principale.__defaults__)
L,M,V8="2027-01-04","2027-01-05","2027-01-08"; A,B="15:33:00","15:43:00"
# X1: la rete cade leggendo l'orologio subito prima dell'ordine su BOXX
m=Mondo(); vero=m.s.get; conta={"n":0}
def get(url,**k):
    if url.endswith("/v2/clock") and any(o["symbol"]=="SPY" for o in m.s.ordini.values()) and conta["n"]==0:
        conta["n"]=1; raise TimeoutError("orologio non letto")
    return vero(url,**k)
m.s.get=get; print("=== X1 rete giu' prima dell'ordine su BOXX"); m.riassunto(m.giro(L,A),"X1"); m.riassunto(m.giro(L,B),"X1")
# X2: programma ucciso mentre aspetta BOXX
m=Mondo(); vero2=m.s.get
def get2(url,**k):
    if "/v2/orders/" in url and m.s.ordini[url.rsplit("/",1)[1]]["symbol"]=="BOXX" and m.s.ora==A: raise KeyboardInterrupt
    return vero2(url,**k)
m.s.get=get2; print("=== X2 ucciso mentre aspetta BOXX")
try: m.giro(L,A)
except KeyboardInterrupt: print("ucciso; in volo", list(m.stato()["in_volo"]), "giri", max(m.stato()["giri"]))
m.riassunto(m.giro(L,B),"X2")
# X3: uscita dal fondo come dice il README
m=Mondo(parti={"20-vigilia":{"quote":0.0,"contanti":10.0,"fermi":82.3}},pos={"BOXX":"82.3"}); E.PARCHEGGIANO=(); print("=== X3 la 20 tolta da PARCHEGGIANO"); m.riassunto(m.giro(L,A),"X3"); m.riassunto(m.giro(M,A),"X3"); E.PARCHEGGIANO=("20-vigilia",)
# X4: stati rovinati in ultimi_prezzi
for u in ([], "x", {"BOXX":None}, {"BOXX":{"prezzo":0,"del":"2027-01-01"}}, {"BOXX":{"prezzo":119.7,"del":None}}, {"BOXX":{"prezzo":float("nan"),"del":"2027-01-01"}}, {"BOXX":{"prezzo":119.7,"del":"2030-01-01"}}):
    m=Mondo(stato={"ultimi_prezzi":u}); print("X4",str(u)[:50],m.giro(L,A))
# X5: 2027 intero con il calendario vero della 20, prezzi a caso e guasti a caso; ogni giorno 15:33 e 15:43
import numpy as np
for seme in (1,2,3):
    c=np.random.default_rng(seme); m=Mondo(); gg=[str(g.date()) for g in E.giorni_borsa(pd.Timestamp("2027-01-04").date(),pd.Timestamp("2027-11-10").date())]
    fuori=[]; blocchi=0; sbagli=0; maxlev=0; deb=0
    for g in gg:
        m.s.fine_giorno("expired" if c.random()<.5 else "filled")
        m.s.prezzi["SPY"]*=1+c.normal(0.0003,0.01); m.s.prezzi["BOXX"]*=1.00011
        m.s.senza_prezzo={x for x in ("BOXX","IEF") if c.random()<.1}; m.s.ore_prezzi={"BOXX":"10:00:00"} if c.random()<.1 else {}
        m.s.come={(g,"BOXX"):["rifiuta","perso","mai",("parziale_chiuso",0.4),("parziale_aperto",0.4),"scartato"][c.integers(6)]} if c.random()<.25 else {}
        if c.random()<.1: m.s.come[(g,"SPY")]=["perso","mai",("parziale_chiuso",0.4),("parziale_aperto",0.4),"scartato"][c.integers(5)]
        m.giro(g,A); r=m.giro(g,B)
        st=m.stato(); p=st["parti"]["20-vigilia"]; dentro=E.quota_20(pd.DatetimeIndex(E.giorni_borsa(pd.Timestamp("2025-06-01").date(),pd.Timestamp(g).date())),pd.Timestamp(g))[0]
        spy_guasto=(g,"SPY") in m.s.come
        if "SPY" not in st["in_volo"] and not spy_guasto and (p["quote"]>0)!=bool(dentro): sbagli+=1; fuori.append((g,dentro,p["quote"],r[1]))
        for s,k in (("SPY","quote"),("BOXX","fermi")):
            if s not in st["in_volo"]: assert abs(p.get(k,0)-float(m.s.pos.get(s,0)))<1e-6,(g,s,p,m.s.pos)
        v=E.valore_parte(p,m.s.prezzi["SPY"],m.s.prezzi["BOXX"]); maxlev=max(maxlev,p["quote"]*m.s.prezzi["SPY"]/v)
        if p["quote"]==0: deb=min(deb,p["contanti"])
        blocchi+=r[1]=="bloccato"
    print(f"=== X5 seme {seme}: {len(gg)} giorni, SPY sbagliato senza guasti sullo SPY {sbagli} {fuori[:4]}, giri bloccati {blocchi}, leva massima {maxlev:.3f}, contanti minimi fuori dallo SPY {deb:.2f}, valore {v:.0f}, ordini BOXX {sum(o['symbol']=='BOXX' for o in m.s.ordini.values())}")
