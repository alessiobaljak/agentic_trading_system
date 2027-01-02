"""Revisione del 2 gennaio 2027 (`../2027-01-02-demo2-boxx.md`): i casi che rompono le regole, con il giro della macchina e l'Alpaca finto dei test. Nessuna rete.
    python3 -W ignore stock/revisioni/repro_demo2_boxx/casi.py                         # il codice del repository
    RADICE_PROVA=<cartella> python3 -W ignore stock/revisioni/repro_demo2_boxx/casi.py # una copia (con stock/demo2/test_esegui.py dentro)"""
from finto import *
import time
E.aspetta.__defaults__ = (lambda x: None,)
g0=E.giro
def giro(*a, **k):
    k.setdefault("dormi", lambda x: None); return g0(*a, **k)
import functools
V.principale.__defaults__ = tuple(giro if x is g0 else x for x in V.principale.__defaults__)
L,M,V8,LU,U="2027-01-04","2027-01-05","2027-01-08","2027-01-11","2027-01-25"
F={"20-vigilia":{"quote":0.0,"contanti":10.0,"fermi":82.3}}
def fuori(): return Mondo(parti=F,pos={"BOXX":"82.3"},stato={"giri":{"2027-01-06":{},"2027-01-07":{}},"interessi_fino_al":"2027-01-07","ultimi_prezzi":{"BOXX":119.7}})
def fai(nome,m,giri):
    print("===",nome)
    for g,o in giri: m.riassunto(m.giro(g,o),nome.split()[0])
m=Mondo(); m.s.come[(L,"SPY")]=("parziale_chiuso",0.4); fai("D SPY in parte e chiuso",m,[(L,"15:33:00"),(M,"15:33:00"),("2027-01-06","15:33:00")])
m=fuori(); m.s.come[(V8,"BOXX")]=("parziale_chiuso",0.4); fai("F BOXX in parte e chiuso",m,[(V8,"15:33:00"),(LU,"15:33:00"),(U,"15:33:00")])
m=Mondo(); m.s.come[(L,"BOXX")]=("parziale_aperto",0.0); fai("G3 BOXX ancora aperto all'entrata",m,[(L,"15:33:00"),(V8,"15:33:00"),(V8,"15:43:00")])
m=fuori(); m.s.come[(V8,"BOXX")]=("parziale_aperto",0.4); fai("G BOXX ancora aperto all'uscita",m,[(V8,"15:33:00"),(U,"15:33:00"),(U,"15:43:00")])
m=Mondo()
for g in (L,M): m.s.come[(g,"BOXX")]="rifiuta"
fai("C BOXX rifiutato",m,[(L,"15:33:00"),(L,"15:43:00"),(M,"15:33:00"),("2027-01-06","15:33:00")])
m=Mondo(); m.s.come[(L,"BOXX")]="perso"; fai("H3 risposta di BOXX persa",m,[(L,"15:33:00"),(L,"15:43:00"),(M,"15:33:00")])
