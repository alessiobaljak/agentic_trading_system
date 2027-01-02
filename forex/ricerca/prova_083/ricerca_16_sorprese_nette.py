"""Ricerca 16: crescita estera a sorpresa contro il dollaro sul conto vero (11:00 di New York, spese, interessi), 2016-2020; forme della posizione e coppie."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083.comune import *
from forex.ricerca.prova_083 import modello as mo, sorprese as so
L = lab(); c = so.eventi(); GG = mo.lavorativi(); GG = GG[(GG >= "2007-01-01") & (GG <= ar.FINE)]; est = [a for a in so.AREE if a != "USD"]
d = so.per_giorno(c, GG, c.Currency.isin(est) & (c.tipo == "cresc")); usa = so.per_giorno(c, GG, (c.Currency == "USD") & (c.tipo == "cresc"))
def seg(hl, x=d): s = x.ewm(halflife=hl).sum(); return (s / s.rolling(750, min_periods=250).std()).clip(-2, 2).shift(1).reindex(L.g)      # sorprese fino a ieri
B = {"SC2": ["USDSEK", "USDNOK"], "SC+ZAR": ["USDSEK", "USDNOK", "USDZAR"], "sei": "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD".split(), "nove": "USDSEK USDNOK USDPLN USDHUF USDCZK USDZAR USDMXN USDSGD USDTRY".split(), "sei+AUD+EUR": "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD EURUSD AUDUSD".split(), "CEeur": "EURPLN EURHUF EURCZK".split(), "SCeur": "EURSEK EURNOK".split()}
q = {}
def S(s, cop): return pd.DataFrame({p: (s if p in ("EURUSD", "AUDUSD") else -s) for p in cop})
for hl in (10, 20, 40, 80, 160): q[f"sei hl{hl}"] = rischio(L, S(seg(hl), B["sei"]), ogni=1)
for n, b in B.items(): q[f"{n} hl40"] = rischio(L, S(seg(40), b))
v = volat(L)
def fisso(s, cop, meta=.10):                       # grandezza proporzionale al segnale (non sempre a volatilita' piena)
    w = S(s, cop) / v[cop] / 16.12 * .10; r = ritorni(L)[cop]; b = (S(pd.Series(1.0, L.g), cop) / v[cop] / 16.12 * .10 * r).sum(axis=1); sb = (np.sqrt((b ** 2).ewm(span=90).mean()) * 16.12).shift(1); return w.mul(meta / sb, axis=0)
for hl in (20, 40, 80): q[f"prop sei hl{hl}"] = fisso(seg(hl), B["sei"])
s = seg(40); q["segno sei hl40"] = fisso(np.sign(s), B["sei"]); q["soglia .5"] = fisso(np.sign(s) * (s.abs() > .5), B["sei"]); q["soglia 1"] = fisso(np.sign(s) * (s.abs() > 1), B["sei"]); q["3gg"] = rischio(L, S(seg(40), B["sei"]), ogni=3); q["5gg"] = rischio(L, S(seg(40), B["sei"]), ogni=5); q["10gg"] = rischio(L, S(seg(40), B["sei"]), ogni=10)
print(tabella(L, q)); print(seg(40)["2016":].resample("QE").mean().round(2).to_string())
