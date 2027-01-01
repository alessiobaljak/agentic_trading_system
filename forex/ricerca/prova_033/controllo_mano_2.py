"""Prova 033: sulle stesse tre operazioni, l'ordine di chiusura (dove si paga la differenza), il punteggio del motore e il segno degli interessi."""
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_033 import motore as m

res = m.gruppo(m.NOVE); S, _, _ = m.segnali_gruppo(m.NOVE, 2)
chiuse = [p for p in res["posizioni"] if p["t1"] is not None]
rng = np.random.default_rng(33)
while True:
    scelte = rng.choice(len(chiuse), 3, replace=False)
    if {chiuse[k]["verso"] for k in scelte} == {1.0, -1.0}: break
for k in scelte:
    p = chiuse[k]; i = p["i"]; c = res["nomi"][i]
    o = [x for x in res["ordini"][p["t1"] - m.N0][1] if x[1] == i]
    if o:
        ts, _, du, v, costo = o[-1]; compra = du * (-1 if res["inv"][i] else 1) > 0
        d = float(spese.differenza(c, [pd.Timestamp(ts)])[0]); sc = spese.scarto(c); per3 = 3 if m.vicino_a_notizia(ts) else 1
        print(f"{c} s motore {S[p['t0'], i]:.3f}/{S[p['t1'], i]:.3f}; chiusura {pd.Timestamp(ts)} compra coppia {compra} differenza {d:.6f} x{per3}; "
              f"spesa mano {abs(du) * v * ((d if compra else 0) + sc) * per3 / p['Q']:.6f} motore {costo / p['Q']:.6f}")
g = [pd.Timestamp("2019-09-06")]; t = spese.tassi().loc[g[0]]
for c in ("USDJPY", "GBPUSD"):
    a = float(spese.notte(c, g, 1)[0]); print(f"{c} comprata: funzione {a:.8f}, a mano {((t[c[:3]] - t[c[3:]]) - 0.0075) / 360:.8f}")
