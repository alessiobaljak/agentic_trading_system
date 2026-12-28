"""Revisione della misura 211: conto esatto in quote (la base e' il gruppo, non lo SPY) invece della formula con le quote della 210."""
import pandas as pd, rifai as R
s = pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/dati/p210_revisione/serie_211.csv", index_col=0, parse_dates=True)
b = (1 + s.gruppo).cumprod(); L = [R.prepara(n) for n in R.OFF]; L = [p for p in L if p["mod"].year >= 2016]
for n, via in (("tutte", ()), ("senza McKesson", ("MCK20",)), ("senza Ecolab e Lockheed", ("ECL20", "LMT16"))):
    v, g, rr, r, _ = R.conto([p for p in L if p["n"] not in via], 2, base=b); a = (1 + r).groupby(r.index.year).prod() - 1; q = (1 + s.SPY).groupby(s.index.year).prod() - 1
    print(n, "%.2f%% %.2f%%" % (100 * v[0], 100 * v[1]), "gruppo da solo %.2f%% %.2f%%" % (100 * g[0], 100 * g[1]), "anni sopra lo SPY", int((a > q).sum()), {y: round(100 * x, 1) for y, x in a.items()} if not via else "")
print("SPY 14.41% -33.72%")
for a in (3, 5, 6, 7, 8, 10):
    M = [R.prepara(n, attesa=a) for n in R.OFF]; M = [p for p in M if p["mod"].year >= 2016]
    for q in (1., .5): v, *_ = R.conto(M, 2, quota=q, base=b); print(f"vendita alla seduta {a}, quota {q:.0%}: {100*v[0]:.2f}% {100*v[1]:.2f}%", end=" | ")
    print()
