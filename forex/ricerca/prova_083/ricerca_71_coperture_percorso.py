"""Ricerca 71: coperture di fine mese, percorso orario di (borsa americana del mese) x (valuta contro dollaro), dal sesto ultimo giorno al quarto del mese dopo; quali ore, quali giorni, quali valute, quali anni."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083.base import pannello
from forex.ricerca.prova_083 import ricette as rc
U = np.log(ar.indici().USD.dropna()); g = rc.lavorativi("2014-10-01"); g = g[g <= ar.FINE]; U = U.reindex(g, method="ffill"); s = pd.Series(1, g); q = [g.year, g.month]; da = s.groupby(q).cumsum(); ult = np.flatnonzero((da == 1).to_numpy()) - 1; ORE = (3, 7, 9, 11, 13, 15); K = {}
GR = {"DKK": ["USDDKK"], "SEK": ["USDSEK"], "NOK": ["USDNOK"], "PLN": ["USDPLN"], "CZK": ["USDCZK"], "HUF": ["USDHUF"], "SGD": ["USDSGD"], "ZAR": ["USDZAR"], "MXN": ["USDMXN"]}
ev = {}
for n, c in GR.items():
    d = pannello(c[0]); M = np.column_stack([np.log(d.xs(h, level="h").o.reindex(g).to_numpy()) for h in ORE]); M = pd.DataFrame(M).ffill().to_numpy(); r = {}
    for i in ult:
        if i < 30 or i + 5 >= len(g): continue
        k0 = i - int(da.iloc[i]); m = U.iloc[i - 4] - U.iloc[k0]; z = np.clip(m / .035, -2, 2)                    # borsa del mese nota quattro giorni prima della fine
        r[g[i]] = -z * (M[i - 6:i + 5].reshape(-1) - M[i - 3, 2]) * 1e4
    ev[n] = pd.DataFrame(r).T
idx = [f"{k}h{h}" for k in range(-7, 0) for h in ORE] + [f"+{k}h{h}" for k in range(1, 5) for h in ORE]; 
for n in ev: ev[n].columns = idx
T = pd.DataFrame({n: e.mean() for n, e in ev.items()}); E = sum(ev[n] for n in ("DKK", "SEK", "NOK", "PLN", "CZK")) / 5; T["EUROPA5"] = E.mean(); T["15-17"] = E[E.index.year <= 2017].mean(); T["18-20"] = E[E.index.year >= 2018].mean(); print(T.round(0).astype(int).to_string())
for a in ("-5h9", "-4h3", "-4h9", "-4h11", "-4h15", "-3h9"):
    print(a, {b: f"{(E[b] - E[a]).mean():.0f} ({(E[b] - E[a]).mean() / (E[b] - E[a]).std() * np.sqrt(len(E)):.1f})" for b in ("-2h11", "-1h3", "-1h9", "-1h11", "-1h13", "-1h15", "+1h3", "+1h9", "+2h9")})
x = E["-1h11"] - E["-4h9"]; print("per anno, punti base", x.groupby(x.index.year).sum().round(0).to_dict(), "mesi in guadagno", round((x > 0).mean(), 2), "mesi", len(x))
