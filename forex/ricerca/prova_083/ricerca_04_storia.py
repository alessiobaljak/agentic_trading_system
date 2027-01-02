"""Ricerca 4: segnali di solo prezzo sui cambi della Banca centrale europea dal 1999: tre pezzi di storia e gli anni di ricerca, prima delle spese (Sharpe del prezzo)."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
b = ar.cambi_bce().ffill(); l = -np.log(b); l["EUR"] = 0.0                       # valore di ogni valuta in euro
def serie(c): a, q = c.split("/"); return l[a] - l[q]                              # A/Q: sale se A si rafforza
CR = "SEK/EUR NOK/EUR NOK/SEK PLN/EUR HUF/EUR CZK/EUR PLN/HUF PLN/CZK HUF/CZK TRY/USD ZAR/USD MXN/USD MXN/ZAR SGD/USD SEK/USD NOK/USD PLN/USD HUF/USD CZK/USD MXN/CAD ZAR/AUD SGD/EUR SGD/AUD NOK/CAD TRY/ZAR".split()
P = pd.DataFrame({c: serie(c) for c in CR}); r = P.diff().clip(-.1, .1); v = np.sqrt((r ** 2).ewm(span=60, min_periods=30).mean()).clip(lower=.0005)
pz = {"99-07": slice("1999-07", "2007"), "08-15": slice("2008", "2015"), "16-20": slice("2016", "2020")}
seg = {}
for k in (3, 5, 10, 20, 60, 120, 250): seg[f"mom{k}"] = ((P - P.shift(k)) / v / np.sqrt(k)).clip(-2, 2)
for k in (20, 60, 120, 250, 500, 750, 1250): seg[f"dist{k}"] = ((P - P.rolling(k).mean()) / P.rolling(k).std()).clip(-2, 2)
def sh(x): return x.mean() / (x.std() + 1e-12) * 16.12
righe = []
for n, z in seg.items():
    w = z / v / 1612; pn = (w.shift(1) * r.shift(-0)).where(r.notna())
    for c in CR: righe.append((n, c, *[round(sh(pn[c][s].dropna()), 2) for s in pz.values()]))
    for c, gr in {"*SC": CR[:2], "*CE": CR[3:6], "*CEx": CR[6:9], "*EM": CR[9:12]}.items(): righe.append((n, c, *[round(sh(pn[gr].mean(axis=1)[s].dropna()), 2) for s in pz.values()]))
d = pd.DataFrame(righe, columns=["seg", "cop", *pz]); d["t"] = (d["99-07"] * np.sqrt(8.5) + d["08-15"] * np.sqrt(8) + d["16-20"] * np.sqrt(5)) / np.sqrt(3)
d.to_csv("/home/user/agentic_trading_system/forex/ricerca/dati/p083/tmp/storia.csv", index=False)
for p in pz: print(p); print(d.pivot(index="cop", columns="seg", values=p)[list(seg)].to_string())
