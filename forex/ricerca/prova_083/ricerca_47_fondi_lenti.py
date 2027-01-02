"""Ricerca 47: chi gestisce denaro per altri (gestori) contro chi lo fa in leva: la variazione delle posizioni di k settimane, valuta per valuta (conferma incrociata su otto valute) e sul paniere, 2015-2020."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083.comune import *
L = lab(9); g = L.g; v = volat(L); q = ar.posizioni(); rit = (q.martedi >= "2018-12-18") & (q.martedi <= "2019-03-05"); q["d"] = q.martedi + pd.Timedelta(days=6); q.loc[rit, "d"] = pd.Timestamp("2019-03-11")       # rapporti usciti in ritardo
def n(t): a = q[f"{t}_positions_long"] - q[f"{t}_positions_short"]; return (a / q.open_interest_all).to_frame("x").assign(v=q.valuta, d=q.martedi).pivot_table(index="d", columns="v", values="x")
AM, LF = n("asset_mgr"), n("lev_money"); SEI = "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD".split(); PA = {"EUR": ("EURUSD", 1), "GBP": ("GBPUSD", 1), "JPY": ("USDJPY", -1), "CHF": ("USDCHF", -1), "CAD": ("USDCAD", -1), "AUD": ("AUDUSD", 1), "NZD": ("NZDUSD", 1), "MXN": ("USDMXN", -1)}
R = pd.DataFrame({c: s * L.F[p] / v[p] for c, (p, s) in PA.items()}).clip(-6, 6); BP = (-L.F[SEI] / v[SEI]).clip(-6, 6).mean(axis=1)
def sh(x): return round(x.mean() / (x.std() + 1e-12) * 16.12, 2)
disp = pd.Series([pd.Timestamp("2019-03-11") if pd.Timestamp("2018-12-18") <= d <= pd.Timestamp("2019-03-05") else d + pd.Timedelta(days=6) for d in AM.index], AM.index)
def giorn(x): y = x.copy(); y.index = disp.reindex(x.index).to_numpy(); return y[~y.index.duplicated(keep="last")].reindex(g, method="ffill", limit=12)
o = {}
for k in (1, 2, 4, 6, 8, 13, 26):
    for nome, X in {"gestori": AM, "leva": LF, "gestori-leva": None}.items():
        f = lambda Z: (Z - Z.shift(k)).div((Z - Z.shift(k)).expanding(20).std()).clip(-2.5, 2.5); S = f(X) if X is not None else (f(AM) - f(LF)) / 2; D = giorn(S); pn = (D * R)["2015-06":]; tot = pn.mean(axis=1); ris = D[["AUD", "NZD", "CAD", "MXN"]].mean(axis=1) - D[["JPY", "CHF"]].mean(axis=1); tt = D.mean(axis=1); a, b = (ris * BP)["2015-06":], (tt * BP)["2015-06":]
        o[f"{nome} {k}"] = {**{c: sh(pn[c]) for c in PA}, "media8": sh(tot), **{f"m{y}"[-3:]: sh(tot[str(y)]) for y in range(2016, 2021)}, "PAN rischio": sh(a), **{f"r{y}"[-3:] + "r": sh(a[str(y)]) for y in range(2016, 2021)}, "PAN tutte": sh(b), **{f"t{y}"[-3:] + "t": sh(b[str(y)]) for y in range(2016, 2021)}}
print(pd.DataFrame(o).T.to_string())
