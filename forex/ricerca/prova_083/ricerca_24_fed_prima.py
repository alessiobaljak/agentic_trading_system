"""Ricerca 24: il dollaro nei giorni dopo la Federal Reserve negli anni 1999-2006, mai guardati quando la finestra e' stata scelta. Date delle riunioni programmate scritte a mano (calendario pubblico della banca)."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo
D = """1999-02-03 1999-03-30 1999-05-18 1999-06-30 1999-08-24 1999-10-05 1999-11-16 1999-12-21 2000-02-02 2000-03-21 2000-05-16 2000-06-28 2000-08-22 2000-10-03 2000-11-15 2000-12-19
2001-01-31 2001-03-20 2001-05-15 2001-06-27 2001-08-21 2001-10-02 2001-11-06 2001-12-11 2002-01-30 2002-03-19 2002-05-07 2002-06-26 2002-08-13 2002-09-24 2002-11-06 2002-12-10 2003-01-29 2003-03-18 2003-05-06 2003-06-25 2003-08-12 2003-09-16 2003-10-28 2003-12-09
2004-01-28 2004-03-16 2004-05-04 2004-06-30 2004-08-10 2004-09-21 2004-11-10 2004-12-14 2005-02-02 2005-03-22 2005-05-03 2005-06-30 2005-08-09 2005-09-20 2005-11-01 2005-12-13 2006-01-31 2006-03-28 2006-05-10 2006-06-29 2006-08-08 2006-09-20 2006-10-25 2006-12-12""".split()
c = ar.calendario_economico(); dopo = sorted(set(c[(c.Currency == "USD") & c.Event.str.contains("^Federal Funds Rate", regex=True)].giorno)); G = mo.lavorativi(); G = G[G <= ar.FINE]
COP = "USDSEK USDNOK USDPLN USDZAR USDSGD USDHUF USDCZK USDMXN EURUSD AUDUSD USDJPY GBPUSD USDCAD EURPLN EURHUF EURCZK EURSEK EURNOK".split(); z, v = mo.unita(COP); z = z * pd.Series({p: 1 if p in ("EURUSD", "AUDUSD", "GBPUSD") else -1 for p in COP}); z["PANIERE"] = z[COP[:5] + ["USDMXN"]].mean(axis=1); z["PRINC"] = z[["EURUSD", "AUDUSD", "USDJPY", "GBPUSD", "USDCAD"]].mean(axis=1); z = z - z.rolling(500, min_periods=60).mean().shift(1)
for nome, dd in {"1999-2006": [pd.Timestamp(x) for x in D], "2007-2020": dopo}.items():
    i = G.searchsorted(pd.DatetimeIndex(dd)); i = i[(i > 70) & (i < len(G))]; print(nome, len(i)); o = {}
    for a, b in ((-6, -1), (-5, 0), (1, 1), (2, 8), (2, 7), (4, 8), (9, 13), (14, 18), (19, 23)):
        s = {}
        for p in z: q = np.array([z[p].to_numpy()[k + a:k + b + 1].sum() for k in i if k + b < len(G)]); q = q[~np.isnan(q)]; s[p] = round(q.mean() / q.std() * np.sqrt(len(q)), 1) if len(q) > 10 else np.nan
        o[f"{a}..{b}"] = s
    print(pd.DataFrame(o).T.to_string())
