"""Ricerca 6: calendario (giorno del mese contato dalla fine, mese dell'anno, giorno della settimana) sui cambi della Banca centrale europea dal 1999, media in punti base al giorno con t."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
b = ar.cambi_bce().ffill(); l = -np.log(b); l["EUR"] = 0.0
P = pd.DataFrame({c: l[c[:3]] - l[c[4:]] for c in "SEK/EUR NOK/EUR PLN/EUR HUF/EUR CZK/EUR USD/EUR TRY/USD ZAR/USD MXN/USD SGD/USD GBP/EUR JPY/EUR AUD/EUR CHF/EUR".split()}); r = P.diff().clip(-.03, .03) * 1e4; r["CE"] = r[["PLN/EUR", "HUF/EUR", "CZK/EUR"]].mean(axis=1); r["EM"] = r[["TRY/USD", "ZAR/USD", "MXN/USD"]].mean(axis=1); r["SC"] = r[["SEK/EUR", "NOK/EUR"]].mean(axis=1)
g = r.index; s = pd.Series(1, g); m = [g.year, g.month]; da = s.groupby(m).cumsum(); fi = da - s.groupby(m).transform("sum") - 1; pos = np.where(fi >= -11, fi, np.minimum(da, 10)); pz = {"99-07": r["1999":"2007"].index, "08-15": r["2008":"2015"].index, "16-20": r["2016":].index}
def t(x): return x.mean() / (x.std() / np.sqrt(x.count()))
for n, ix in pz.items():
    x = r.loc[ix]; q = pd.Series(pos, g).loc[ix]; d = x - x.mean(); print(n, "giorno dalla fine del mese (negativo) o dall'inizio: t"); print(d.groupby(q).apply(t).round(1).T.to_string())
for n, ix in pz.items(): x = r.loc[ix] - r.loc[ix].mean(); print(n, "mese: media punti base al giorno"); print(x.groupby(x.index.month).mean().round(1).T.to_string())
for n, ix in pz.items(): x = r.loc[ix] - r.loc[ix].mean(); print(n, "giorno settimana t"); print(x.groupby(x.index.dayofweek).apply(t).round(1).T.to_string())
