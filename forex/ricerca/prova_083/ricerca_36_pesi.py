"""Ricerca 36: quanto peso alle sorprese e quanto al ciclo della Fed; memoria media; conferma del prezzo su piu' orizzonti; paniere. Conto lungo 2008-2020 e conto vero 2016-2020 (esecuzione alle 9:00 di New York)."""
import numpy as np, pandas as pd, sys
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.lungo import *
from forex.ricerca.prova_083.comune import lab, tabella, volat, ritorni, stat
from forex.ricerca.prova_083.ricerca_25_combina import Q, g, c, cic, norm, I, est, cr, P, SEI, tr
from forex.ricerca.prova_083.ricerca_26_conto_vero import paniere as pv, ciclo, F as Fv, tend, FED
L = lab(9); fl = norm(sum(norm(I(est & cr, h)) for h in (20, 40, 60, 90))).shift(1).fillna(0); C = cic([(2, 8, -1)]); fv = norm(sum(Fv(h) for h in (20, 40, 60, 90))).reindex(L.g); Cv = ciclo([(2, 8, -1)], L.g)
tl = sum(np.sign(tr[k]) for k in (10, 20, 40, 60, 120)) / 5; tv = sum(np.sign(tend(L, k, SEI)) for k in (10, 20, 40, 60, 120)) / 5
a, b = {}, {}
LOW = ["USDSEK", "USDNOK", "USDSGD"]; M4 = ["USDSEK", "USDNOK", "USDZAR", "USDSGD"]; M5 = ["USDSEK", "USDNOK", "USDPLN", "USDZAR", "USDSGD"]
for wf, wc in ((1, 0), (0, 1), (.25, 1), (.35, 1), (.5, 1), (.75, 1), (1, 1)):
    k = .10 * 1.0; n = f"F{wf} C{wc}"; a[n] = P(wf * fl + 2 * wc * C, SEI, k, .1); b[n] = pv(L, wf * fv + 2 * wc * Cv, SEI, k, .1)
    if wf: h = fl * (1 + .5 * np.sign(fl) * tl); hv = fv * (1 + .5 * np.sign(fv) * tv); a[n + " conf.5"] = P(wf * h + 2 * wc * C, SEI, k, .1); b[n + " conf.5"] = pv(L, wf * hv + 2 * wc * Cv, SEI, k, .1); h = fl * (1 + np.sign(fl) * tl); hv = fv * (1 + np.sign(fv) * tv); a[n + " conf1"] = P(wf * h + 2 * wc * C, SEI, k, .1); b[n + " conf1"] = pv(L, wf * hv + 2 * wc * Cv, SEI, k, .1)
for n, x in {"LOW": LOW, "M4": M4, "M5": M5, "SEI+2": SEI + ["EURUSD", "AUDUSD"]}.items(): a["F.35 C1 " + n] = P(.35 * fl + 2 * C, x, .1, .1); b["F.35 C1 " + n] = pv(L, .35 * fv + 2 * Cv, x, .1, .1); a["C1 " + n] = P(2 * C, x, .1, .1); b["C1 " + n] = pv(L, 2 * Cv, x, .1, .1)
if __name__ == "__main__": print(righe(Q, a)); print(tabella(L, b))
