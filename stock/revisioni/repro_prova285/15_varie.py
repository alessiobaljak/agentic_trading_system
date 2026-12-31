"""3 e 5. Misure sparse citate nel rapporto: senza le cinque migliori e senza il 2021 insieme, anni tolti dalla serie, pareggio del prestito punto per punto, azioni per operazione, corti aperti nel crollo del 2020."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285")
import numpy as np, pandas as pd
import motore as M

e, B, A, f, S = M.prepara(); y = M.SPY_R


def an(r):
    a = M.sintesi(r); return round(a["annuo"] * 100, 2), round(a["discesa"] * 100, 2)


r, info, o = M.conto(f, S); best = set(o.nlargest(5, "pnl").cik); anno = pd.Series(M.K[f.i].year, index=f.index)
for p in (.03, .20):
    g = f[~f.cik.isin(best) & (anno != 2021)]
    print(p, "senza le 5 migliori e senza entrate 2021: posto ai saltati", an(M.conto(g, S, prestito=p)[0]), "posto vuoto", an(M.conto(g[g.cik.isin(o.cik)], S, prestito=p, tetto=9)[0]))
    q = M.conto(f, S, prestito=p)[0]
    for a in (2021, 2022):
        print(p, "anno", a, "tolto dalla serie: V1", an(q[q.index.year != a]), "SPY", an(y[y.index.year != a]))
print("annuo per prestito", {round(float(p), 2): an(M.conto(f, S, prestito=p)[0])[0] for p in np.arange(.26, .40, .01)})
az = pd.Series([z.noz / S[z.cik]["ap"][z.i] for z in o.itertuples()])
print("azioni per operazione: mediana", az.median(), "massimo", round(az.max()), "sotto 100", int((az < 99.5).sum()), "su", len(az))
c = [1 - (S[z.cik]["c"] * S[z.cik]["f"])[z.x] / (S[z.cik]["ap"][z.i] * S[z.cik]["f"][z.i]) for z in o.itertuples()]
print("resa del corto senza rientri: peggiore", round(min(c), 2), o.sim.iloc[int(np.argmin(c))], "migliore", round(max(c), 2))
g1, g2 = M.K.get_loc("2020-02-19"), M.K.get_loc("2020-03-23")
print("corti aperti nel crollo del 2020", [z.sim for z in o.itertuples() if z.i <= g2 and z.x >= g1])
d = r - y
print("giorno peggiore", r.idxmin().date(), round(r.min() * 100, 2), "SPY", round(y[r.idxmin()] * 100, 2), "| differenza peggiore", d.idxmin().date(), round(d.min() * 100, 2))
print("sedute con almeno un corto", len({k for z in o.itertuples() for k in range(z.i, z.x + 1)}), "su", M.N, "| guadagni su perdite", round(o.pnl[o.pnl > 0].sum() / -o.pnl[o.pnl < 0].sum(), 2))
print("Sortino", *[round(z.mean() / np.sqrt((np.minimum(z, 0) ** 2).mean()) * 252 ** .5, 2) for z in (r, y)])
