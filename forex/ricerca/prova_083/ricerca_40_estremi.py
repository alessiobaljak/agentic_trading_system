"""Ricerca 40: dopo un movimento estremo (k giorni oltre s volte il normale) la valuta torna o continua? Tutte le valute dell'area, 1999-2020, rendimento in volatilita' dei giorni dopo, tre pezzi."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo
GR = {"CEeur": "EURPLN EURHUF EURCZK".split(), "SCeur": "EURSEK EURNOK".split(), "EMusd": "USDTRY USDZAR USDMXN".split(), "altriusd": "USDSEK USDNOK USDPLN USDHUF USDCZK USDSGD".split(), "incroci": ["EURNOK", "EURSEK"]}; COP = sorted(set(sum(GR.values(), []))); z, _ = mo.unita(COP); z = -z["1999-06":]; cs = z.fillna(0).cumsum(); g = z.index; righe = []
for gr, cop in list(GR.items())[:4]:
    for k in (1, 3, 5, 10, 20, 60):
        m = (cs[cop] - cs[cop].shift(k)) / np.sqrt(k)
        for s in (1.5, 2.0, 2.5, 3.0):
            for verso in (-1, 1):                       # -1 = la valuta e' caduta
                for h in (5, 10, 20, 60):
                    f = (cs[cop].shift(-h - 1) - cs[cop].shift(-1)) / np.sqrt(h); e = (m * verso > s); vals = []
                    for p in cop:
                        i = np.flatnonzero(e[p].to_numpy()); u = -999
                        for j in i:
                            if j - u >= h and np.isfinite(f[p].iloc[j]): vals.append((g[j].year, f[p].iloc[j])); u = j
                    v = pd.DataFrame(vals, columns=["a", "r"]); t = lambda x: round(x.mean() / x.std() * np.sqrt(len(x)), 1) if len(x) > 7 else 0
                    righe.append((gr, k, s, "caduta" if verso < 0 else "salita", h, len(v), round(v.r.mean(), 2), t(v.r), t(v.r[v.a <= 2007]), t(v.r[(v.a > 2007) & (v.a <= 2015)]), t(v.r[v.a > 2015])))
d = pd.DataFrame(righe, columns="gr k s verso tenuta n media t t1 t2 t3".split()); d["k3"] = np.where((np.sign(d.t1) == np.sign(d.t2)) & (np.sign(d.t2) == np.sign(d.t3)), d[["t1", "t2", "t3"]].abs().min(axis=1), 0)
print(len(d)); print(d.sort_values("k3", ascending=False).head(25).to_string()); print(d.reindex(d.t.abs().sort_values(ascending=False).index).head(15).to_string())
