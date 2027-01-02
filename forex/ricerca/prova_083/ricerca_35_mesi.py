"""Ricerca 35: mese dell'anno sul paniere contro dollaro e mezzo mese, 1999-2020, t sui singoli mesi (22 osservazioni)."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083 import modello as mo
COP = "USDSEK USDNOK USDPLN USDZAR USDSGD USDMXN EURUSD AUDUSD USDJPY EURPLN EURHUF EURCZK EURSEK EURNOK USDTRY".split(); z, _ = mo.unita(COP); z = z["1999-06":] * pd.Series({p: 1 if p in ("EURUSD", "AUDUSD") else -1 for p in COP}); z["PANIERE"] = z[COP[:6]].mean(axis=1); z["CE"] = z[COP[9:12]].mean(axis=1); z["SC"] = z[COP[12:14]].mean(axis=1); z["EM3"] = z[["USDZAR", "USDMXN", "USDTRY"]].mean(axis=1); g = z.index
m = z[["PANIERE", "EURUSD", "AUDUSD", "USDJPY", "CE", "SC", "EM3", "USDZAR", "USDSGD"]].fillna(0).groupby([g.year, g.month]).sum(); m = m - m.mean(); o = {}
for c in m: u = m[c].unstack(); o[c] = (u.mean() / u.std() * np.sqrt(u.count())).round(1); o[c + " 2010+"] = (u.loc[2010:].mean() / u.loc[2010:].std() * np.sqrt(11)).round(1)
print(pd.DataFrame(o).T.to_string())
# ultimo semestre: stesso mese imparato dal passato (media espansiva) contro il segno
u = m["PANIERE"].unstack(); print({k: round(u.shift(1).expanding(6).mean().mul(u).loc[2006:][k].mean(), 2) for k in range(1, 13)})
