"""Ricerca 3: ritorno verso la media, per orizzonte, su ogni coppia e coppie sintetiche fra parenti."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083.comune import *
L = lab(); lc = np.log(L.C); v = volat(L); q = {}
sint = {"NOKSEK": ("EURSEK", "EURNOK"), "PLNHUF": ("EURHUF", "EURPLN"), "PLNCZK": ("EURCZK", "EURPLN"), "HUFCZK": ("EURCZK", "EURHUF"), "MXNZAR": ("USDZAR", "USDMXN")}
# sintetica A/B = a lungo della prima gamba e corto della seconda: NOKSEK = EURSEK/EURNOK
def pesi(nome, seg):
    W = pd.DataFrame(0.0, L.g, sorted({nome} if nome not in sint else set(sint[nome])))
    if nome in sint: W[sint[nome][0]] += seg; W[sint[nome][1]] -= seg
    else: W[nome] = seg
    return W
for nome in ["EURSEK", "EURNOK", "NOKSEK", "USDSEK", "USDNOK", "EURPLN", "EURHUF", "EURCZK", "PLNHUF", "PLNCZK", "HUFCZK", "USDMXN", "USDZAR", "MXNZAR", "USDSGD", "SGDJPY", "USDTRY"]:
    p = lc[nome] if nome in lc else lc[sint[nome][0]] - lc[sint[nome][1]]
    vv = np.sqrt((p.diff() ** 2).ewm(span=60, min_periods=20).mean()).shift(1).clip(lower=.0008)
    for k in (10, 20, 60, 120, 250):
        z = ((p - p.rolling(k).mean()) / (p.rolling(k).std())).shift(1).clip(-2, 2); q[f"{nome} r{k}"] = pesi(nome, (-z * .10 / 16.12 / vv).clip(-5, 5))
print(tabella(L, q))
