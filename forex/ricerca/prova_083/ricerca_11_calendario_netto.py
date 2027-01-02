"""Ricerca 11: la decisione col calendario imparato, con spese e interessi, per coppia, 2016-2020."""
import numpy as np, pandas as pd, sys
from forex.ricerca.prova_083.comune import *
from forex.ricerca.prova_083 import modello as mo
L = lab(); G = mo.lavorativi(); cas = mo.casella(G); anni = range(2016, 2021)
COP = "EURSEK EURNOK EURPLN EURHUF EURCZK USDSEK USDNOK USDPLN USDHUF USDCZK USDTRY EURTRY USDZAR ZARJPY USDMXN USDSGD SGDJPY".split()
z, _ = mo.unita(COP, G); vg = volat(L)[COP]; costo = L.cost[COP] ; gi = {d: i for i, d in enumerate(G)}; T = L.T
def interessi(d):                                     # al giorno di calendario lavorativo, media (365/260 notti)
    t = T.loc[d]; a = np.array([t[p[:3]] - t[p[3:]] for p in COP]); from forex.ricerca import spese; m = np.array([max(spese.MARGINE.get(p[:3], .0075), spese.MARGINE.get(p[3:], .0075)) for p in COP]); return (a - m) / 360 * 1.4, (-a - m) / 360 * 1.4
def prova(nucleo, ritira, mese=0.0, forza=1.0, H=25, porta=True):
    mu = mo.profilo(z, cas, 22, anni, nucleo, ritira); mm = mo.profilo(z, G.month.to_numpy() - 1, 12, anni, [1.0], ritira * 2); pos = np.zeros(len(COP)); W = pd.DataFrame(0.0, L.g, COP); E = W.copy()
    for d in L.g[L.g >= "2016-01-04"]:
        i = gi[d]; k = slice(i + 1, i + 1 + H); v = vg.loc[d].to_numpy(); att = (mu[d.year][cas[k]] + mese * mm[d.year][G.month.to_numpy()[k] - 1]) * forza * v; il, ic = interessi(d) if porta else (np.zeros(len(COP)) - 1e-5,) * 2
        pos, _ = mo.decidi(att, costo.loc[d].to_numpy(), il, ic, pos, H); W.loc[d] = pos
    return W
if __name__ == "__main__":
    q = {}; N3 = [1, 1, 1]; N5 = [.5, 1, 1, 1, .5]; 
    for nome, a in {"n3": (N3, 300), "n5": (N5, 300), "n5 mese": (N5, 300, 1.0), "n5 mezza": (N5, 300, 0, .6)}.items():
        W = prova(*a); w = W * (.10 / 16.12) / vg
        for p in COP: q[f"{nome} {p}"] = w[[p]]
        for g, c in {"CASA9": CASA, "TUTTE": COP}.items(): q[f"{nome} {g}"] = rischio(L, W[c])
    t = pd.DataFrame({k: esito(L, x) for k, x in q.items()}).T; print(t.to_string())
