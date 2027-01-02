"""Prova 081, quarantaseiesimo giro: altri flussi con un motivo, tenuti almeno un giorno: pagamenti giapponesi dei giorni 5-10-15-20-25-30, fine dell'anno fiscale giapponese, ultimi giorni dell'anno,
giorni prima e dopo le feste americane, inizio e fine trimestre contro dollaro."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc, lab
from forex.ricerca.prova_081.lab import riga, tabella, prova, G10
CAL = rc.CAL; m, n = (x.to_numpy() for x in rc.posti()); R = []; dom = CAL + pd.offsets.BDay(1)
def paga(d):
    """Vero se in quel giorno feriale si regola un 5, 10, 15, 20, 25 o 30 (se cade di sabato o domenica vale il venerdì prima)."""
    k = {d.day} | ({(d + pd.Timedelta(days=1)).day, (d + pd.Timedelta(days=2)).day} if d.dayofweek == 4 else set()); return bool(k & {5, 10, 15, 20, 25, 30})
g = np.array([paga(x) for x in dom]); y = lab.mercato("L")["avanti"]["JPY"] * -1e4; t = lambda x: round(x.mean() / x.std() * len(x) ** .5, 2)
print("dollaro-yen nel giorno dei pagamenti: media bp", round(y[g].mean(), 1), "t", t(y[g]), "| altri giorni", round(y[~g].mean(), 1), t(y[~g]), "| per anno", y[g].groupby(y[g].index.year).mean().round(1).to_dict())
R.append(riga("yen venduto nei giorni dei pagamenti", pd.DataFrame({"JPY": np.where(g, -1.0, 0.0)}, index=CAL), "L"))
fest = pd.DatetimeIndex([d for a in range(2016, 2021) for d in (pd.Timestamp(a, 7, 4), pd.Timestamp(a, 11, 22 + (3 - pd.Timestamp(a, 11, 1).dayofweek) % 7), pd.Timestamp(a, 9, 1 + (0 - pd.Timestamp(a, 9, 1).dayofweek) % 7), pd.Timestamp(a, 12, 25))])
pf = np.isin(CAL.values, (fest - pd.offsets.BDay(2)).values) | np.isin(CAL.values, (fest - pd.offsets.BDay(1)).values); tri = np.isin(CAL.month, (3, 6, 9, 12))
for nome, ms in (("due giorni prima delle feste americane", pf), ("ultimi 3 giorni del trimestre", tri & (m <= 3) & (m >= 1)), ("primi 3 giorni del trimestre", (~tri | tri) & np.isin(CAL.month, (1, 4, 7, 10)) & (n <= 3)), ("ultimi 8 giorni dell'anno", (CAL.month == 12) & (m <= 7)), ("marzo dal 15, yen", (CAL.month == 3) & (CAL.day >= 15))):
    c = ["JPY"] if "yen" in nome else G10; a = riga(nome + ", valute comprate", pd.DataFrame({v: np.where(ms, 1 / len(c), 0.0) for v in c}, index=CAL), "L"); b = riga(nome + ", valute vendute", pd.DataFrame({v: np.where(ms, -1 / len(c), 0.0) for v in c}, index=CAL), "L"); R.append(a if a["lordo"] > 0 else b)
print(tabella(R))
