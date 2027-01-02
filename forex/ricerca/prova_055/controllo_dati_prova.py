"""Prova 055: ritardi di esecuzione, giorni senza chiusura e due notti di controllo (dollaro davanti e dietro)."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system")
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_055")
from forex.ricerca import spese
import motore as m

T, _ = m.bersagli(); d = m.carica(); r = m.conto(T["B"], d)
righe = []
rit, anni, mancanti = [], [], {}
for e, lista in r["ordini"].items():
    for p, k, f in lista:
        if d["ritardo"][k, p] > 5:
            rit.append(d["ritardo"][k, p]); anni.append(m.CAL[k].year)
righe.append(f"ordini B oltre 5 minuti: {len(rit)}; mediana minuti {np.median(rit):.0f}; oltre 120 minuti {sum(x > 120 for x in rit)}; massimo {max(rit):.0f}; per anno {pd.Series(anni).value_counts().sort_index().to_dict()}")
for c in m.COPPIE:
    mancanti[c] = int(np.isnan(np.load(m.FUORI / f"giorni_{c}.npz")["chiusura"]).sum())
righe.append(f"coppie-giorno senza nessun prezzo: {sum(mancanti.values())} su {len(m.CAL) * 48}; le prime {sorted(mancanti.items(), key=lambda x: -x[1])[:4]}")
t = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/tassi.csv", index_col=0, parse_dates=True)
for c, g in (("USDTRY", "2019-03-06"), ("EURUSD", "2023-03-07")):
    g = pd.Timestamp(g); x = t[t.index < g].iloc[-1] / 100
    marg = max(spese.MARGINE.get(c[:3], .0075), spese.MARGINE.get(c[3:], .0075))
    for lato in (1, -1):
        righe.append(f"notte {c} {g.date()} lato {lato}: a mano {(lato * (x[c[:3]] - x[c[3:]]) - marg) / 360 * (3 if g.dayofweek == (3 if c in spese.GIOVEDI else 2) else 1):.9f} strumento {spese.notte(c, [g], lato)[0]:.9f} tassi {x[c[:3]]:.4f} {x[c[3:]]:.4f}")
(m.FUORI / "controllo_dati_prova.txt").write_text("\n".join(righe) + "\n"); print("\n".join(righe))
