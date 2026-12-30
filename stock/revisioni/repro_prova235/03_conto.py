"""Passo 3: V1, V2, V3 rifatte da zero; confronto con le serie consegnate; anno per anno. Uso: python3 03_conto.py <cartella yahoo>"""
import sys; sys.dont_write_bytecode = True
import motore as m, pandas as pd, numpy as np
Y = sys.argv[1]; g, A, C, K, dv = m.prezzi(Y); su = m.stato(g); spy = m.spy_tenuto(Y, g, A.SPY.iloc[0])
v = pd.read_csv(m.R / "prova_235" / "serie_giornaliere.csv", parse_dates=["data"]).set_index("data")
P = {"V1": ((.9, .1, 0), (1, 0, 0)), "V2": ((.8, .2, 0), (1, 0, 0)), "V3": ((0, .3, 0), (0, 0, .3))}
print("sedute", len(g), "stato uguale", (su == v.premio_negativo_la_sera_prima.astype(bool).to_numpy()).all(), "giorni con VIXY", su.sum(), "SPY diff max", np.abs(spy - v.SPY).max())
print("SPY", {k: round(z, 2) for k, z in m.mis(spy).items()}); T = {"SPY": m.anni(spy)}
for n, (al, ba) in P.items():
    x, o, cm = m.conto(g, A, C, K, dv, su, al, ba); T[n] = m.anni(x)
    f, _, _ = m.conto(g, A, C, K, dv, su, al, ba, intere=False, commissione=0.0)
    print(n, {k: round(z, 2) for k, z in m.mis(x).items()}, "ordini", o, "diff max giorno", f"{np.abs(x - v[n]).max():.1e}", "| frazionarie senza commissione", round(m.mis(f)["tot"], 1))
T = pd.DataFrame(T); T["V1-SPY"] = T.V1 - T.SPY; print(T.round(1).T.to_string())
