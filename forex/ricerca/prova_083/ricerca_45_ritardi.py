"""Ricerca 45: dopo quanti giorni una sorpresa di crescita estera si vede nel cambio: Sharpe del segnale fatto solo con le sorprese di una fascia di ritardo; paniere contro dollaro e altri bersagli, tre pezzi; e sorprese mescolate."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca.prova_083 import modello as mo, sorprese as so
from forex.ricerca import anni_di_ricerca as ar
c = so.eventi(); G = mo.lavorativi(); G = G[(G >= "2007-01-01") & (G <= ar.FINE)]; COP = "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD EURUSD AUDUSD USDJPY EURPLN EURHUF EURCZK EURSEK EURNOK".split(); z, _ = mo.unita(COP); z = z.reindex(G) * pd.Series({p: 1 if p in ("EURUSD", "AUDUSD") else -1 for p in COP})
B = {"PANIERE": z[COP[:6]].mean(axis=1), "EURUSD": z.EURUSD, "AUDUSD": z.AUDUSD, "JPY": z.USDJPY, "CE/EUR": z[COP[9:12]].mean(axis=1), "SC/EUR": z[COP[12:]].mean(axis=1)}
est = (c.Currency != "USD") & (c.tipo == "cresc"); d = so.per_giorno(c, G, est); us = so.per_giorno(c, G, (c.Currency == "USD") & (c.tipo == "cresc"))
def sh(x): return round(x.mean() / (x.std() + 1e-12) * 16.12, 2)
o = {}; fasce = ((1, 1), (2, 2), (3, 5), (6, 10), (11, 20), (21, 40), (41, 80), (81, 160), (161, 250))
for nome, s in {"estero": d, "usa": us}.items():
    for a, b in fasce:
        x = s.rolling(b - a + 1).sum().shift(a); x = (x / x.rolling(500, min_periods=120).std()).clip(-2.5, 2.5); r = {n: sh((x * y)["2008":]) for n, y in B.items()}; p = x * B["PANIERE"]; o[f"{nome} ritardo {a}-{b}"] = {**r, "08-11": sh(p["2008":"2011"]), "12-15": sh(p["2012":"2015"]), "16-20": sh(p["2016":])}
print(pd.DataFrame(o).T.to_string())
# segnali mescolati: le sorprese cambiano giorno a caso a blocchi di 60 giorni
rng = np.random.default_rng(83); p0 = B["PANIERE"]; f = lambda s: (lambda m: sh(((m / m.rolling(750, min_periods=200).std()).clip(-2.5, 2.5).shift(2) * p0)["2008":]))(s.ewm(halflife=40).sum()); vero = f(d); fin = []
for k in range(500): i = np.arange(len(G)); u = rng.integers(60, len(G) - 60); fin.append(f(pd.Series(np.roll(d.to_numpy(), u), G)))
fin = np.array(fin); print("vero", vero, "mescolati: media", fin.mean().round(2), "dev", fin.std().round(2), "95%", np.quantile(fin, .95).round(2), "massimo", fin.max(), "quota sopra il vero", (fin >= vero).mean())
