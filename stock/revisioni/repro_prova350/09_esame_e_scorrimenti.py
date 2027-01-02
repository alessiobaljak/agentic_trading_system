"""Le due probabilita' con lo sconto, l'esame con il codice della sessione (giudizio.py), e i 1.000 scorrimenti della condizione 6 (seme 350) rifatti col conto del revisore. Piu' t senza il 2020, per settimane e per mesi."""
import sys, math, json
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent)); sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from scipy import stats
import base as b
t = b.titoli(); notti = pd.DatetimeIndex(sorted(t.g.unique())); c = b.contanti(notti); sp = b.spy(notti); m, _ = b.somma_v0(notti); Y = notti.year
v = b.vix(); md = {}
for g in notti:
    n = int(np.searchsorted(v.index.values, np.datetime64(g), side="left")); h = v.to_numpy()[:n]; md[g] = (1.9 if h[-1] > np.quantile(h, .8) else 1.0, 1.5 if h[-1] > np.median(h[-252:]) else 1.0)
m1 = pd.Series({g: a[0] for g, a in md.items()}); m2 = pd.Series({g: a[1] for g, a in md.items()}); M = {"V0": m, "V1": m1, "V2": m2}
S = pd.read_csv(b.RADICE / "prova_350" / "serie.csv.gz", index_col=0, parse_dates=True)
X = {k: b.rifai(t, a, c)[0] for k, a in M.items()}; F = {k: b.rifai(t, pd.Series(a.mean(), index=notti), c)[0] for k, a in M.items()}
print("differenza dalle serie salvate", {k: f"{np.abs(X[k]-S[k]).max():.0e}" for k in X}, {k: f"{np.abs(F[k]-S[k+'_fissa']).max():.0e}" for k in F})
def prob(x, altri, N):
    x = np.asarray(x); n = len(x); sr = x.mean() / x.std(ddof=1); g3, g4 = stats.skew(x, bias=False), stats.kurtosis(x, bias=False) + 3; ne = min(n, max(3, round(n * np.var(x) / b.nw(x, 20))))
    a = [s for s in altri if abs(s * math.sqrt(n / 252)) <= 3]; a = a if len(a) >= 2 else altri
    sd = np.std(np.array(a) / 252 ** .5, ddof=1); e = .5772156649; s0 = sd * ((1 - e) * stats.norm.ppf(1 - 1 / N) + e * stats.norm.ppf(1 - 1 / (N * math.e)))
    d = math.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr * sr); return stats.norm.cdf((sr - s0) * math.sqrt(ne - 1) / d), stats.norm.cdf(sr * math.sqrt(ne - 1) / d)
d = {k: X[k] - sp for k in X}; f = {k: X[k] - F[k] for k in X}; u = {k: X[k] - c for k in X}
for nome, q in (("oltre lo SPY", d), ("oltre la somma fissa", f), ("oltre i contanti", u)): print("probabilita'", nome, "con sconto per 3 e senza", [round(float(z), 4) for z in prob(q["V0"], [b.sharpe(z) for z in q.values()], 3)])
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio
for nome, x in (("2018-2024", X["V0"]), ("2018-2024 con 0,01% in piu'", b.rifai(t, m, c, 1e-4)[0]), ("2018-2024 con 0,02% in piu'", b.rifai(t, m, c, 2e-4)[0])):
    r = E.esame(x, confronto=sp, contanti=c, sharpe_versioni=[b.sharpe(z) for z in u.values()], n_versioni=3); print("giudizio della sessione", nome, giudizio(r)["scritta"], "| t", round(r["in_vigore"]["t_robusto"], 2), "prob di battere lo SPY", round(r["confronto_spy"]["probabilita_di_battere_lo_spy"], 3))
x = u["V0"]; w = x.groupby(x.index.to_period("W")).sum(); me = x.groupby(x.index.to_period("M")).sum()
print("t: a notte 20 ritardi", round(b.t_robusto(x), 2), "65", round(b.t_robusto(x, 65), 2), "| settimane (4)", round(b.t_robusto(w, 4), 2), "| mesi (3)", round(b.t_robusto(me, 3), 2), "| senza 2020", round(b.t_robusto(x[Y != 2020]), 2), "| senza 2020-21", round(b.t_robusto(x[~Y.isin([2020, 2021])]), 2), "| 2021-24", round(b.t_robusto(x[Y >= 2021]), 2))
dd = d["V0"]; print("media oltre lo SPY, punti l'anno per anno:", (100 * (X["V0"].groupby(Y).apply(lambda z: np.prod(1 + z) - 1) - sp.groupby(Y).apply(lambda z: np.prod(1 + z) - 1))).round(1).to_dict())
rng = np.random.default_rng(350); soglia = b.annuo(X["V0"]); R = []; J = pd.read_csv(b.RADICE / "prova_350" / "scorrimenti.csv")
for i in range(1000):
    k = int(rng.integers(60, len(m) - 60 + 1)); R.append((k, b.annuo(b.rifai(t, pd.Series(np.roll(m.to_numpy(), k), index=notti), c)[0])))
R = pd.DataFrame(R, columns=["k", "a"]); print("scorrimenti: pari o sopra", int((R.a >= soglia).sum()), "mediana", round(100 * R.a.median(), 2), "massimo", round(100 * R.a.max(), 2), "| stessi passi del file", bool((R.k == J.passo).all()), "differenza massima", np.abs(R.a - J.annuo).max())
