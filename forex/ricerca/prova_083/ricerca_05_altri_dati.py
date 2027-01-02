"""Ricerca 5: dati di altri mercati come segnale, tenuta media 5 giorni (posizioni sovrapposte), Sharpe del prezzo prima delle spese, per valuta."""
import numpy as np, pandas as pd, warnings, sys; warnings.filterwarnings("ignore")
from forex.ricerca.prova_083.comune import *
from forex.ricerca.prova_083.segnali import comuni
L = lab(); X = comuni(L); H = int(sys.argv[1]) if len(sys.argv) > 1 else 5
ben = {"SEK/EUR": ("EURSEK", -1), "NOK/EUR": ("EURNOK", -1), "PLN/EUR": ("EURPLN", -1), "HUF/EUR": ("EURHUF", -1), "CZK/EUR": ("EURCZK", -1), "SEK/USD": ("USDSEK", -1), "NOK/USD": ("USDNOK", -1), "PLN/USD": ("USDPLN", -1), "HUF/USD": ("USDHUF", -1),
       "MXN/USD": ("USDMXN", -1), "ZAR/USD": ("USDZAR", -1), "TRY/USD": ("USDTRY", -1), "SGD/USD": ("USDSGD", -1), "EUR/USD": ("EURUSD", 1), "AUD/USD": ("AUDUSD", 1)}
v = volat(L); F = pd.DataFrame({k: s * L.F[p] / v[p] for k, (p, s) in ben.items()}).loc["2016":]; F = F.clip(-6, 6)
def sh(x): return x.mean() / (x.std() + 1e-12) * 16.12
out = {}; anni = {}
for n in X:
    z = (X[n] - (X[n].mean() if n in ("finemese", "iniziomese") else 0)).rolling(H).mean().loc["2016":].fillna(0); pn = F.mul(z, axis=0); out[n] = pn.apply(sh).round(2)
    a = (pn.mean(axis=1)).groupby(pn.index.year).apply(sh).round(1); anni[n] = a
d = pd.DataFrame(out).T; d["media"] = d.mean(axis=1).round(2); d = d.join(pd.DataFrame(anni).T); print(d.to_string())
