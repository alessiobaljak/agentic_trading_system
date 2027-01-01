"""Conto rifatto a mano, senza motore.operazione, su poche operazioni. Stampa i prezzi solo a schermo."""
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_028 import motore as M

for c, de, du in [("USDJPY", "2020-11-04", "2020-11-05"), ("GBPUSD", "2022-03-15", "2022-03-16")]:
    m = dati.minuti(c, [int(de[:4])])
    t1 = pd.Timestamp(de + " 16:00").tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    t2 = pd.Timestamp(du + " 16:00").tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    a, b = m.loc[t1:].iloc[0], m.loc[t2:].iloc[0]
    tass = pd.read_csv("forex/ricerca/tassi.csv", index_col=0, parse_dates=True)
    r = tass.loc[:pd.Timestamp(de) - pd.Timedelta(days=1)].iloc[-1]          # noto il giorno prima
    s = 0.00002
    n_notti = 3 if pd.Timestamp(de).dayofweek == 2 else 1
    if c == "GBPUSD":
        d = spese.differenza(c, [a.name])[0]
        pin, pout = a.o * (1 + d) * (1 + s), b.o * (1 - s)
        g = pout / pin - 1
        n = ((r.GBP - r.USD) / 100 - 0.0075) / 360 * n_notti
        lordo = b.o / a.o - 1
    else:
        d = spese.differenza(c, [b.name])[0]
        pin, pout = a.o * (1 - s), b.o * (1 + d) * (1 + s)
        gi = dati.giorni(c)["c"]
        cm = (1 / gi.loc[:pd.Timestamp(du) - pd.Timedelta(days=1)].iloc[-1]) / (1 / gi.loc[:pd.Timestamp(de) - pd.Timedelta(days=1)].iloc[-1])
        g = -(pout / pin - 1) * cm
        n = (-(r.USD - r.JPY) / 100 - 0.0075) / 360 * n_notti
        lordo = -(b.o / a.o - 1) * cm
    x = M.operazione(c, pd.Timestamp(de), pd.Timestamp(du))
    print(c, a.name, round(a.o, 5), b.name, round(b.o, 5), "diff %.5f%% notti %d tassi USD %.3f altra %.3f" % (d * 100, n_notti, r.USD, r[M.valuta(c)]))
    print("  a mano: lordo %.6f%% netto_prezzi %.6f%% notte %.6f%% netto %.6f%%" % (lordo * 100, g * 100, n * 100, (g + n) * 100))
    print("  motore: lordo %.6f%% netto_prezzi %.6f%% notte %.6f%% netto %.6f%% per3 %s" % (x["lordo"] * 100, (x["netto"] - x["notte"]) * 100, x["notte"] * 100, x["netto"] * 100, x["per3"]))
