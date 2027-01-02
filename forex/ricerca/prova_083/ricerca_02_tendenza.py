"""Ricerca 2: tendenza (o ritorno) per orizzonte e gruppo di coppie, tutto in rischio uguale."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083.comune import *
L = lab(); lc = np.log(L.C); v = volat(L); q = {}
G10 = "EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD EURGBP EURJPY EURCHF AUDNZD AUDCAD AUDJPY".split()
for nome, gr in {"SC": SC, "CE": CE, "EM": EM, "AS": AS, "AREA": AREA, "G10": G10}.items():
    for k in (3, 5, 10, 20, 40, 60, 120, 250):
        z = ((lc - lc.shift(k)).shift(1) / (v * np.sqrt(k)))[gr].clip(-2, 2); q[f"{nome} t{k}"] = L.conto(rischio(L, z, ogni=3))
print(tab(q))
