"""Ricerca 46: posizioni dei fondi (tutte le valute insieme contro dollaro e il peso da solo), livello e variazione, sul paniere 2016-2020, prima delle spese e per anno."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083.comune import *
L = lab(9); g = L.g; v = volat(L); q = ar.posizioni(); q["d"] = q.martedi + pd.Timedelta(days=6); q = q[~((q.martedi >= "2018-12-18") & (q.martedi <= "2019-03-05"))]
SEI = "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD".split(); F = (-L.F[SEI] / v[SEI]).clip(-6, 6); B = {"PANIERE": F.mean(axis=1), "MXN": F.USDMXN, "ZAR": F.USDZAR, "SC": F[["USDSEK", "USDNOK"]].mean(axis=1), "CE/EUR": (-L.F[CE[:3]] / v[CE[:3]]).mean(axis=1), "EURUSD": L.F.EURUSD / v.EURUSD}
def sh(x): return round(x.mean() / (x.std() + 1e-12) * 16.12, 2)
T = {}
for tipo in ("asset_mgr", "lev_money", "nonrept"):
    a, b = (f"{tipo}_positions_long", f"{tipo}_positions_short") if tipo != "nonrept" else ("nonrept_positions_long_all", "nonrept_positions_short_all"); n = ((q[a] - q[b]) / q.open_interest_all).to_frame("x").assign(v=q.valuta, d=q.d).pivot_table(index="d", columns="v", values="x")
    for nome, s in {"tutte": n.sub(n.expanding(20).mean()).div(n.expanding(20).std()).mean(axis=1), "MXN": n.MXN, "rischio": n[["AUD", "NZD", "CAD", "MXN"]].mean(axis=1) - n[["JPY", "CHF"]].mean(axis=1)}.items():
        T[f"{tipo} {nome} livello"] = s; 
        for k in (1, 4, 13): T[f"{tipo} {nome} var{k}"] = s - s.shift(k)
o = {}
for k, s in T.items():
    x = ((s - s.expanding(20).mean()) / s.expanding(20).std()).clip(-2.5, 2.5).reindex(g, method="ffill", limit=8).fillna(0); o[k] = {n: sh((x * y)["2016":]) for n, y in B.items()}; p = (x * B["PANIERE"])["2016":]; o[k].update({str(a): sh(p[str(a)]) for a in range(2016, 2021)})
print(pd.DataFrame(o).T.to_string())
