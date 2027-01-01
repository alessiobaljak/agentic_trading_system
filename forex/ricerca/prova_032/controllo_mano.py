"""Tre operazioni della versione fissata, scelte a caso con seme 32, rifatte dai prezzi a un minuto senza usare le funzioni di calcola.py."""
import numpy as np
import pandas as pd
import calcola as K
from forex.ricerca import spese
from forex.ricerca.dati import minuti

s = K.scelte("A")
s = s[s.giorno >= "2016-01-01"].reset_index(drop=True)
rng = np.random.default_rng(32)
scelti = [rng.choice(s.index[s.lato > 0]), rng.choice(s.index[s.lato < 0]), rng.choice(s.index)]
NY = "America/New_York"


def ora(g, h, m):
    return (g + pd.Timedelta(hours=h, minutes=m)).tz_localize(NY).tz_convert("UTC").tz_localize(None)


for k in scelti:
    r = s.loc[k]
    g = r.giorno
    ieri = g - pd.offsets.BDay(1)
    forza = {"USD": 0.0}
    for v, (c, segno) in K.PRINCIPALE.items():
        m = minuti(c, [g.year, ieri.year] if ieri.year != g.year else [g.year])
        a = m[(m.index >= ora(ieri, 14, 30)) & (m.index < ora(ieri, 15, 0))].c.iloc[-1]
        b = m[(m.index >= ora(g, 8, 10)) & (m.index < ora(g, 8, 15))].c.iloc[-1]
        forza[v] = segno * np.log(b / a)
    m = minuti(r.coppia, [g.year])
    e = m[m.index >= ora(g, 8, 20)]
    x = m[m.index >= ora(g, 15, 0)]
    te, tx, pe, px = e.index[0], x.index[0], e.o.iloc[0], x.o.iloc[0]
    me, mx = (3 if K.tripla([te])[0] else 1), (3 if K.tripla([tx])[0] else 1)
    d = spese.differenza(r.coppia, [te if r.lato > 0 else tx])[0] * (me if r.lato > 0 else mx)
    se, sx = spese.scarto(r.coppia) * me, spese.scarto(r.coppia) * mx
    netto = (px * (1 - sx)) / (pe * (1 + d + se)) - 1 if r.lato > 0 else -((px * (1 + d + sx)) / (pe * (1 - se)) - 1)
    lordo = r.lato * (px / pe - 1)
    o = K.operazioni(s.loc[[k]]).iloc[0]
    alto, basso = max(forza, key=forza.get), min(forza, key=forza.get)
    print(g.date(), "forze: sale", alto, "%.4f%%" % (forza[alto] * 100), "scende", basso, "%.4f%%" % (forza[basso] * 100))
    print(" ", r.coppia, "lato", r.lato, "entrata NY", te.tz_localize("UTC").tz_convert(NY).strftime("%H:%M"), "uscita NY", tx.tz_localize("UTC").tz_convert(NY).strftime("%H:%M"), "UTC", te.strftime("%H:%M"), tx.strftime("%H:%M"))
    print("  prezzi (solo schermo)", pe, px, "differenza %.5f%% scarto %.4f%% %.4f%% per3 %d %d" % (d * 100, se * 100, sx * 100, me, mx))
    print("  a mano: lordo %.5f%% netto %.5f%% | programma: %.5f%% %.5f%% notte %.5f" % (lordo * 100, netto * 100, o.lordo * 100, o.netto * 100, o.notte))

g = pd.Timestamp("2023-03-15")
t = spese.tassi().loc[g]
for c in ("EURUSD", "USDJPY"):
    a, b = t[c[:3]], t[c[3:]]
    print("notte tripla", c, g.date(), "tassi %.4f %.4f" % (a, b), "a mano compra %.7f vende %.7f" % ((a - b - .0075) * 3 / 360, (b - a - .0075) * 3 / 360), "spese.notte", spese.notte(c, [g], 1)[0].round(7), spese.notte(c, [g], -1)[0].round(7))
