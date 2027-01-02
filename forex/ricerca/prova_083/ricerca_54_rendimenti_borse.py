"""Ricerca 54: rendimenti a due anni e borse del resto del mondo contro Stati Uniti come motivo lento per il paniere, 2015-2020: memoria, ritardo, anni; oro e petrolio allo stesso modo."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083.comune import *
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.segnali import altro
L = lab(9); g = L.g; v = volat(L); BP = (-L.F[rc.PAESI] / v[rc.PAESI]).clip(-6, 6).mean(axis=1)
def sh(x): return round(x.mean() / (x.std() + 1e-12) * 16.12, 2)
R = ar.rendimenti().reindex(g, method="ffill"); I = np.log(ar.indici().reindex(g, method="ffill")); est = ["EUR", "GBP", "SEK", "AUD", "JPY"]; Ie = ["EUR", "GBP", "SEK", "NOK", "AUD", "CAD", "JPY", "CHF", "NZD", "ZAR", "MXN", "SGD", "HKD"]
X = {"tassi esteri": R[est].mean(axis=1), "tassi usa": R.USD, "tassi esteri-usa": R[est].mean(axis=1) - R.USD, "euro": R.EUR, "borse estere-usa": I[Ie].mean(axis=1) - I.USD, "borse estere": I[Ie].mean(axis=1), "borsa usa": I.USD, "oro": np.log(altro("XAUUSD", g)), "brent": np.log(altro("BCOUSD", g)), "emergenti-usa": I[["ZAR", "MXN", "TRY"]].mean(axis=1) - I.USD}
o = {}
for n, x in X.items():
    for k in (5, 10, 20, 40, 60, 120, 250):
        s = x - x.shift(k); s = (s / s.rolling(250, min_periods=60).std()).clip(-2.5, 2.5); r = {}
        for rit in (1, 3, 6, 11, 21): r[f"rit{rit}"] = sh((s.shift(rit) * BP)["2016":])
        p = (s.shift(1) * BP)["2016":]; o[f"{n} {k}"] = {**r, **{str(a): sh(p[str(a)]) for a in range(2016, 2021)}}
print(pd.DataFrame(o).T.to_string())
