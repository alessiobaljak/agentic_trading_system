"""Ricerca 9: finestre di calendario dentro il mese, su tutte le coppie ricavabili dai cambi della Banca centrale europea, t per pezzo; si cercano quelle con lo stesso segno in tutti e tre."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
b = ar.cambi_bce().ffill(); l = -np.log(b); l["EUR"] = 0.0; val = ["SEK", "NOK", "PLN", "HUF", "CZK", "TRY", "ZAR", "MXN", "SGD"]; cop = [f"{v}/{q}" for v in val for q in ("EUR", "USD", "JPY", "AUD", "CAD")] + ["NOK/SEK", "PLN/HUF", "ZAR/MXN", "HUF/CZK", "EUR/USD", "AUD/USD", "JPY/USD"]
P = pd.DataFrame({c: l[c[:3]] - l[c[4:]] for c in cop}); r = P.diff().clip(-.03, .03) * 1e4; g = r.index; s = pd.Series(1, g); m = [g.year, g.month]; da = s.groupby(m).cumsum(); fi = da - s.groupby(m).transform("sum") - 1
pz = {"99-07": slice("1999", "2007"), "08-15": slice("2008", "2015"), "16-20": slice("2016", "2020")}; righe = []
def fin(a, z):                                     # giorni di cambio i cui rendimenti si prendono: da a (escluso) a z
    k = pd.Series(False, g)
    for d in range(a + 1, z + 1):
        if d == 0: continue
        k |= (fi == d) if d < 0 else (da == d)
    return k
for a in range(-9, 13):
    for n in (3, 5, 8):
        z = a + n
        if a < 0 <= z: z += 0
        k = fin(a, z)
        for c in cop:
            x = r[c].where(k); q = x.groupby([g.year * 12 + g.month + (fi.where(fi >= -11, -99) < 0).astype(int) * (a < 0)]).sum(min_count=1).dropna(); y = (q.index - 1) // 12
            t = [q[(y >= u) & (y <= w)] for u, w in ((1999, 2007), (2008, 2015), (2016, 2020))]; righe.append((c, a, z, *[round(v.mean() / v.std() * np.sqrt(len(v)), 1) if len(v) > 20 else 0 for v in t], *[round(v.mean(), 1) if len(v) else np.nan for v in t]))
d = pd.DataFrame(righe, columns=["cop", "da", "a", "t1", "t2", "t3", "m1", "m2", "m3"]); d["min"] = np.where((np.sign(d.t1) == np.sign(d.t2)) & (np.sign(d.t2) == np.sign(d.t3)), d[["t1", "t2", "t3"]].abs().min(axis=1), 0); d["som"] = d[["t1", "t2", "t3"]].sum(axis=1).abs() / 1.732
print(d.sort_values("som", ascending=False).head(45).to_string()); print(len(d))
