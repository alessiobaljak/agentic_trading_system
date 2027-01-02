"""Ricerca 20: posizione proporzionale al segnale, composti fra aree e tipi di sorpresa, paniere, sul conto lungo."""
import numpy as np, pandas as pd, sys
from forex.ricerca.prova_083 import modello as mo, sorprese as so
from forex.ricerca.prova_083.lungo import *
COP = "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD USDTRY USDHUF USDCZK EURUSD AUDUSD EURSEK EURNOK EURPLN EURHUF EURCZK".split(); Q = Lungo(COP); g = Q.g; SEI = COP[:6]
c = so.eventi(); est = c.Currency != "USD"; cr = c.tipo == "cresc"; pr = c.tipo == "prez"
def I(m, hl, pesi=True): return so.per_giorno(c, g, m, pesi).ewm(halflife=hl).sum()
def norm(s, k=2.5): return (s / s.rolling(750, min_periods=200).std()).clip(-k, k)
def paniere(s, cop, meta=.10, fascia=.25, cov=90):
    """Paniere a rischio uguale contro dollaro, grandezza proporzionale al segnale; cambia solo quando il segnale si e' mosso di 'fascia'."""
    sg = pd.Series({p: 1.0 if p in ("EURUSD", "AUDUSD") else -1.0 for p in cop}); b = (sg / Q.v[cop] / 161.2); rb = (b * Q.R[cop]).sum(axis=1); vb = (np.sqrt((rb ** 2).ewm(span=cov, min_periods=30).mean()) * 16.12).shift(1); x = s.shift(1).fillna(0).to_numpy(); y = np.zeros(len(x)); 
    for i in range(1, len(x)): y[i] = x[i] if abs(x[i] - y[i - 1]) > fascia else y[i - 1]
    w = b.mul(pd.Series(y, g) * meta / vb, axis=0); k = w.abs().sum(axis=1); return w.mul((5 / k).clip(upper=1), axis=0)
if __name__ == "__main__":
    q = {}; F = {h: norm(I(est & cr, h)) for h in (20, 40, 60, 90)}; U = {h: norm(I(~est & cr, h)) for h in (20, 40, 60, 90)}; P = {h: norm(I(est & pr & (c.Currency != "JPY"), h)) for h in (20, 40, 60, 90)}; PU = norm(I(~est & pr, 40)); EG = norm(I(c.Currency.isin(["EUR", "GBP"]) & cr, 40)); AL = norm(I(est & cr & ~c.Currency.isin(["EUR", "GBP"]), 40)); JP = norm(I((c.Currency == "JPY") & pr, 40)); TE = norm(I(est & (c.tipo == "tasso"), 10)).fillna(0)
    for h in F: q[f"F{h}"] = paniere(F[h], SEI)
    q["F multi"] = paniere(norm(F[20] + F[40] + F[90]), SEI); q["F40 senza fascia"] = paniere(F[40], SEI, fascia=0); q["F40 fascia.5"] = paniere(F[40], SEI, fascia=.5)
    for b in (.25, .5, 1): q[f"F-{b}U"] = paniere(norm(F[40] - b * U[40]), SEI)
    for b in (.25, .5, 1): q[f"F+{b}P"] = paniere(norm(F[40] + b * P[40]), SEI)
    q["EG+AL"] = paniere(norm(EG + AL), SEI); q["F-PU"] = paniere(norm(F[40] - .5 * PU), SEI); q["F-JPprez"] = paniere(norm(F[40] - .5 * JP), SEI); q["F+.5TE"] = paniere(norm(F[40] + .5 * TE), SEI)
    for n, b in {"SEK NOK": COP[:2], "SEK NOK ZAR": ["USDSEK", "USDNOK", "USDZAR"], "SEK NOK ZAR MXN": ["USDSEK", "USDNOK", "USDZAR", "USDMXN"], "SEK NOK PLN ZAR": ["USDSEK", "USDNOK", "USDPLN", "USDZAR"], "+SGD": ["USDSEK", "USDNOK", "USDPLN", "USDZAR", "USDSGD"], "sei+EUR AUD": SEI + ["EURUSD", "AUDUSD"], "nove": COP[:9], "nove+2": COP[:11], "solo ZAR": ["USDZAR"], "solo SEK": ["USDSEK"], "solo PLN": ["USDPLN"]}.items(): q[f"F40 {n}"] = paniere(F[40], b)
    print(righe(Q, q))
