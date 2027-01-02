"""Ricerca 65: il dollaro dopo la Fed e' piu' forte se i dati americani (crescita, prezzi, occupati) hanno sorpreso in su? 2008-2020, due meta'."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo, sorprese as so
from forex.ricerca.prova_083.ricerca_57_ricette_prima import FED
G = mo.lavorativi(); z, _ = mo.unita("USDSEK USDNOK USDPLN USDZAR USDSGD USDMXN".split(), G); b = z.mean(axis=1); b = b / b.rolling(250, min_periods=60).std(); x = b.fillna(0).to_numpy(); g = z.index; c = so.eventi(); gg = g[g >= "2007-01-01"]; i = g.searchsorted(FED[(FED >= "2008-01-01") & (FED <= "2020-12-10")]); y = np.array([x[k + 2:k + 9].sum() for k in i]); an = g[i].year; o = []
T = {"usa crescita": (c.Currency == "USD") & (c.tipo == "cresc"), "usa prezzi": (c.Currency == "USD") & (c.tipo == "prez"), "usa occupati": (c.Currency == "USD") & c.Event.str.contains("Non-Farm|Unemployment Rate|ADP", regex=True), "estero crescita": (c.Currency != "USD") & (c.tipo == "cresc"), "estero prezzi": (c.Currency != "USD") & (c.tipo == "prez"), "indagini usa": (c.Currency == "USD") & c.Event.str.contains("PMI|Sentiment|Confidence|Index", regex=True)}
for n, m in T.items():
    d = so.per_giorno(c, gg, m)
    for h in (10, 30, 90): s = d.ewm(halflife=h).sum(); s = (s / s.rolling(750, min_periods=200).std()).shift(1).reindex(g).to_numpy()[i]; ok = np.isfinite(s); p, q = ok & (an <= 2013), ok & (an > 2013); cc = lambda k: round(np.corrcoef(s[k], y[k])[0, 1], 2); o.append((n, h, cc(ok), cc(p), cc(q), round(y[ok & (s > 0)].mean(), 2), round(y[ok & (s <= 0)].mean(), 2)))
print(pd.DataFrame(o, columns="dati memoria corr corr08-13 corr14-20 se_sopra se_sotto".split()).to_string()); print("caso: una correlazione vera di zero sta entro", round(2 / np.sqrt(len(y)), 2))
