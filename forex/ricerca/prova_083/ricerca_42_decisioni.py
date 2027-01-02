"""Ricerca 42: le decisioni sui tassi fuori dagli Stati Uniti (decisione meno attesa) come segnale; quante sono, memoria, da sole e con le sorprese di crescita; conto lungo."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import sorprese as so
from forex.ricerca.prova_083.lungo import *
from forex.ricerca.prova_083.ricerca_25_combina import Q, g, c, norm, P, SEI, cic, est, cr, I
from forex.ricerca.prova_083.ricerca_36_pesi import fl, C
t = c[(c.tipo == "tasso") & est]; print(t.groupby(["Currency", "Event"]).agg(n=("s", "size"), sorprese=("s", lambda x: int((x.abs() > 1e-9).sum()))).sort_values("sorprese", ascending=False).head(12).to_string())
raw = ar.calendario_economico(); raw["a"], raw["f"], raw["p"] = (so._num(raw[k]) for k in ("Actual", "Forecast", "Previous")); dec = raw[raw.Event.isin(["Official Bank Rate", "Minimum Bid Rate", "Main Refinancing Rate", "Overnight Rate", "Cash Rate", "Official Cash Rate", "Libor Rate", "SNB Policy Rate", "BOJ Policy Rate", "Overnight Call Rate", "Federal Funds Rate", "Policy Rate"])]
dec = dec.assign(mossa=dec.a - dec.p, sorp=dec.a - dec.f); print(dec.groupby(["Currency", "Event"]).agg(n=("a", "count"), mosse=("mossa", lambda x: int((x.abs() > 1e-9).sum())), sorprese=("sorp", lambda x: int((x.abs() > 1e-9).sum()))).to_string())
def gior(x, col): x = x[x[col].notna()]; i = g.searchsorted(x.giorno); ok = i < len(g); return pd.Series(x[col].to_numpy()[ok], g[i[ok]]).groupby(level=0).sum().reindex(g).fillna(0)
e = dec[dec.Currency != "USD"]; u = dec[dec.Currency == "USD"]; q = {}
def nn(s): return (s / s.rolling(750, min_periods=150).std()).clip(-2.5, 2.5).shift(1).fillna(0)
for hl in (5, 10, 20, 40, 90):
    q[f"sorpresa decisioni {hl}"] = P(nn(gior(e, "sorp").ewm(halflife=hl).sum())); q[f"mosse {hl}"] = P(nn(gior(e, "mossa").ewm(halflife=hl).sum())); q[f"mosse est-usa {hl}"] = P(nn((gior(e, "mossa") / 4 - gior(u, "mossa")).ewm(halflife=hl).sum())); q[f"segno sorpresa {hl}"] = P(nn(gior(e.assign(z=np.sign(e.sorp.round(4))), "z").ewm(halflife=hl).sum()))
for w in (.25, .5, .75):
    for hl in (10, 20): q[f"F+{w}sorp{hl}"] = P(fl + w * nn(gior(e, "sorp").ewm(halflife=hl).sum())); q[f"F+{w}segno{hl}"] = P(fl + w * nn(gior(e.assign(z=np.sign(e.sorp.round(4))), "z").ewm(halflife=hl).sum()))
q["F"] = P(fl); print(righe(Q, q))
