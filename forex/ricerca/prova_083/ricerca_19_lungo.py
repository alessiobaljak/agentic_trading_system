"""Ricerca 19: i pezzi (sorprese, calendario nel mese, mese dell'anno, tendenza della lira) sul conto lungo 2008-2020 con le spese."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083 import modello as mo, sorprese as so
from forex.ricerca.prova_083.lungo import *
COP = "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD USDTRY USDHUF USDCZK EURSEK EURNOK EURPLN EURHUF EURCZK".split(); Q = Lungo(COP); g = Q.g; SEI = COP[:6]; CE = COP[-3:]
c = so.eventi(); est = c.Currency != "USD"; cr = c.tipo == "cresc"; d = so.per_giorno(c, g, est & cr)
def norm(s, k=2.0): return (s / s.rolling(750, min_periods=200).std()).clip(-k, k).shift(1)
q = {}
def S(s, cop): return pd.DataFrame({p: -s for p in cop})
for hl in (20, 40, 60, 90): q[f"sorpr{hl}"] = Q.rischio(S(norm(d.ewm(halflife=hl).sum()), SEI))
q["sorpr40 fascia"] = Q.rischio(S(norm(d.ewm(halflife=40).sum()), SEI), fascia=.3); q["sorpr40 CE"] = Q.rischio(S(norm(d.ewm(halflife=40).sum()), CE)); q["sorpr40 SEK NOK ZAR"] = Q.rischio(S(norm(d.ewm(halflife=40).sum()), ["USDSEK", "USDNOK", "USDZAR"]))
z, _ = mo.unita(COP); anni = range(2008, 2021)
def cal(nu, rit, lim=0.0, mese=0.0, cop=COP[:7]):
    mu = mo.profilo(z, Q.cas, 22, anni, nu, rit); mm = mo.profilo(z, Q.G.month.to_numpy() - 1, 12, anni, [1.0], rit); W = pd.DataFrame(0.0, g, COP)
    for i, (d_, k) in enumerate(zip(g, Q.pos)):
        if d_.year >= 2008: W.iloc[i] = mu[d_.year][Q.cas[k + 1]] + mese * mm[d_.year][Q.G.month[k + 1] - 1]
    W = W[list(cop)]; return (W * (W.abs() > lim)) * 20
for n, a in {"cal7": ([1] * 7, 300), "cal11": ([1] * 11, 300), "cal7 .03": ([1] * 7, 300, .03), "cal7 .05": ([1] * 7, 300, .05), "cal5 .05": ([1] * 5, 300, .05), "cal7+mese": ([1] * 7, 300, 0, 1.0), "cal7+mese .05": ([1] * 7, 300, .05, 1.0), "solo mese": ([0] * 7, 300, 0, 1.0)}.items():
    q[n] = Q.rischio(cal(*a)); 
q["solo mese CE"] = Q.rischio(cal([0] * 7, 300, 0, 1.0, CE)); q["cal7 .05 CE"] = Q.rischio(cal([1] * 7, 300, .05, 0, CE)); l = mo.cambi(Q.G).reindex(g)
for p in ("USDTRY", "USDZAR", "USDMXN", "USDNOK", "USDSEK"):
    lp = l[p[:3]] - l[p[3:]]
    for k in (20, 60): t = ((lp - lp.shift(k)) / Q.v[p] / np.sqrt(k)).clip(-2, 2).shift(1); q[f"tend {p} {k}"] = Q.rischio(pd.DataFrame({p: t}), tetto=2)
print(righe(Q, q))
