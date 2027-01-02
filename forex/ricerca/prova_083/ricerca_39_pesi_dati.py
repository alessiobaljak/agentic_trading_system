"""Ricerca 39: pesi dei singoli dati economici imparati solo dal passato (tirati verso il peso comune del loro gruppo), contro pesi uguali; conto lungo 2011-2020."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca.prova_083.lungo import *
from forex.ricerca.prova_083.ricerca_25_combina import Q, g, c, norm, P, SEI, cic, est, cr, I, pan
d = c[["Currency", "Event", "tipo", "peso", "z", "giorno"]].copy(); i = g.searchsorted(d.giorno); d = d[i < len(g)]; d["i"] = i[i < len(g)]; d["ev"] = d.Currency + "|" + d.Event; d["gr"] = np.where(d.Currency == "USD", "USD_", "EST_") + d.tipo + "_" + d.peso.astype(str); x = pan.fillna(0).to_numpy(); cs = np.concatenate([[0], np.cumsum(x)])
def segnale(H=20, lam=60, hl=40, tutto=True, comune=True):
    j = d.i.to_numpy(); fwd = np.where(j + 2 + H < len(cs), cs[np.minimum(j + 2 + H, len(cs) - 1)] - cs[np.minimum(j + 2, len(cs) - 1)], np.nan); S = pd.Series(0.0, g); forza = np.zeros(len(d)); an = g.year.to_numpy()[j]
    for y in range(2010, 2021):
        fine = g.searchsorted(pd.Timestamp(f"{y}-01-01")); k = (j + 2 + H < fine); q = d[k].assign(zy=d.z[k] * fwd[k], zz=d.z[k] ** 2); G = q.groupby("gr")[["zy", "zz"]].sum(); bg = (G.zy / (G.zz + 300)); e = q.groupby("ev")[["zy", "zz"]].sum(); gr = q.drop_duplicates("ev").set_index("ev").gr; pr = gr.map(bg); be = (e.zy + lam * pr) / (e.zz + lam) if not comune else pr
        t = an == y; forza[t] = d.ev[t].map(be).fillna(0).to_numpy() * d.z.to_numpy()[t]
    return pd.Series(forza, j).groupby(level=0).sum().reindex(range(len(g))).fillna(0).set_axis(g)
q = {}; b = norm(I(est & cr, 40)); b[:"2010"] = 0; q["pesi uguali 2010+"] = P(b.shift(1).fillna(0))
def nn(s): r = s.copy(); return (r / r.rolling(750, min_periods=120).std()).clip(-2.5, 2.5)
for H in (10, 20, 40):
    for com in (True, False):
        for lam in ((60,) if com else (60, 200)): f = nn(segnale(H, lam, comune=com).ewm(halflife=40).sum()); q[f"imparati H{H} {'gruppo' if com else 'dato'} {lam}"] = P(f.shift(1).fillna(0))
o = {}
for k, W in q.items(): n, l, lev = Q.conto(W); n = n["2011":]; y = n.groupby(n.index.year).sum() * 100; o[k] = {"lordo": sh(l["2011":]), "netto": sh(n), "11-15": sh(n[:"2015"]), "16-20": sh(n["2016":]), **{str(a): round(v) for a, v in y.items()}}
print(pd.DataFrame(o).T.to_string())
