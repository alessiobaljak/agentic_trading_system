"""Prova 081, primo giro: ogni misura da sola, fra le nove valute principali (e con le altre), quote a rischio uguale."""
import sys
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, EM, VAL, quote, riga, tabella
ora = int(sys.argv[1]) if len(sys.argv) > 1 else 11; R = []
def fai(nome, s, **k): R.append(riga(nome, quote(s, ora, **k), ora))
for c, nome in ((G10, "g10"), (VAL, "tutte")):
    for k in (1, 2, 3, 5, 10, 21, 42, 63, 126, 252): fai(f"mom{k} {nome}", sg.momento(k, ora), col=c)
    for a in (1, 3, 5): fai(f"valore{a} {nome}", -sg.valore(a), col=c)
    fai(f"interessi {nome}", sg.interessi(), col=c)
    for k in (21, 63, 126, 252): fai(f"camb_interessi{k} {nome}", sg.interessi() - sg.interessi().shift(k), col=c)
    for k in (1, 2, 5, 10, 21, 63, 126): fai(f"borsa{k} {nome}", (sg.borse() - sg.borse().shift(k))[[x for x in c if x in sg.borse()]])
    for v in (1, 3, 5, 10, 21, 63): fai(f"sorprese{v} {nome}", sg.indice_sorprese(v), col=[x for x in c if x not in ("SEK","NOK","MXN","ZAR","TRY","PLN","HUF","CZK","SGD")]) if c is G10 else None
d2 = sg.due_anni(); cc = ["AUD", "EUR", "GBP", "JPY", "SEK"]
for k in (1, 2, 3, 5, 10, 21, 42, 63, 126): fai(f"dueanni{k}", d2[cc] - d2[cc].shift(k))
fai("dueanni livello", d2[cc])
for n in ("gestori", "veloci", "piccoli"):
    fai(f"fondi {n} livello", sg.fondi_giorno(n)); fai(f"fondi {n} contro media", sg.fondi_giorno(n, lambda t: t - t.rolling(52, min_periods=26).mean()))
    for k in (1, 4, 13): fai(f"fondi {n} camb{k}", sg.fondi_giorno(n, lambda t: t - t.shift(k)))
print(tabella(R))
