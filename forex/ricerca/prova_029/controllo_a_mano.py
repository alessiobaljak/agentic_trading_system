"""Conto rifatto a mano, senza motore.operazione, su tre operazioni. Stampa i prezzi solo a schermo."""
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_029 import motore as M

tass = pd.read_csv("forex/ricerca/dati/p029/tassi_2000_2012.csv", index_col=0, parse_dates=True)
for c, de, du in [("GBPUSD", "2006-06-28", "2006-06-29"), ("USDJPY", "2007-09-17", "2007-09-18"), ("USDSEK", "2010-11-02", "2010-11-03")]:
    m = pd.read_parquet(f"forex/ricerca/dati/minuti/{c}_{de[:4]}.parquet")
    t1 = pd.Timestamp(de + " 16:00").tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    t2 = pd.Timestamp(du + " 16:00").tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    a, b = m.loc[t1:].iloc[0], m.loc[t2:].iloc[0]
    r = tass.loc[:pd.Timestamp(de) - pd.Timedelta(days=1)].iloc[-1] / 100          # noto il giorno prima
    ore = (dati.calendario() + pd.Timedelta(hours=16)).tz_localize("America/New_York")
    d = 2 * float(spese.differenza(c, ore).mean())
    s = 2 * 0.00002
    n_notti = 3 if pd.Timestamp(de).dayofweek == 2 else 1
    if c.endswith("USD"):
        g = float(b.o) * (1 - s) / (float(a.o) * (1 + d) * (1 + s)) - 1
        n = (r[c[:3]] - r.USD - 0.0075) / 360 * n_notti
        lordo = float(b.o) / float(a.o) - 1
    else:
        gi = m.copy()
        gi.index = gi.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)
        ch = gi.c.groupby(gi.index.normalize()).last()
        cm = float(ch.loc[:pd.Timestamp(de) - pd.Timedelta(days=1)].iloc[-1]) / float(ch.loc[:pd.Timestamp(du) - pd.Timedelta(days=1)].iloc[-1])
        g = -(float(b.o) * (1 + d) * (1 + s) / (float(a.o) * (1 - s)) - 1) * cm
        n = (r[c[3:]] - r.USD - 0.0075) / 360 * n_notti
        lordo = -(float(b.o) / float(a.o) - 1) * cm
    x = M.operazione(c, pd.Timestamp(de), pd.Timestamp(du))
    print(c, a.name, round(float(a.o), 5), b.name, round(float(b.o), 5), "diff %.4f%% notti %d tasso dollaro %.4f altra %.4f" % (d * 100, n_notti, r.USD, r[M.valuta(c)]))
    print("  a mano: lordo %.6f%% prezzi %.6f%% notte %.6f%% netto %.6f%%" % (lordo * 100, g * 100, n * 100, (g + n) * 100))
    print("  motore: lordo %.6f%% prezzi %.6f%% notte %.6f%% netto %.6f%%" % (x["lordo"] * 100, (x["netto2"] - x["notte"]) * 100, x["notte"] * 100, x["netto2"] * 100))
