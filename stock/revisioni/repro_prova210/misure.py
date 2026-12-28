"""Revisione della prova 210: misure della sezione D (anni, concentrazione, esposizione, clima di mercato) dalle serie del revisore."""
import numpy as np, pandas as pd, rifai as R
o = pd.read_csv(R.QUI / "operazioni.csv", parse_dates=["entrata", "uscita"]); S = {p: pd.read_csv(R.QUI / f"serie_{p}.csv", index_col=0, parse_dates=True) for p in (1, 2)}
for p, s in S.items():
    for c in ("V0", "SPY"):
        r = s[c]; e = (1 + r).cumprod(); d = e / e.cummax().clip(lower=1) - 1; sotto = (d < -1e-12).astype(int); dur = sotto.groupby((sotto == 0).cumsum()).sum().max(); neg = np.minimum(r, 0)
        print(p, c, f"Sharpe {r.mean()/r.std()*252**.5:.2f} Sortino {r.mean()/(neg**2).mean()**.5*252**.5:.2f} discesa {100*d.min():.1f}% durata massima {dur} sedute")
    dentro = pd.Series(False, s.index)
    for z in o.itertuples(): dentro |= (s.index > z.entrata) & (s.index <= z.uscita)
    print("  giorni con un'offerta aperta", int(dentro.sum()), f"({100*dentro.mean():.1f}%)"); x = s.V0 - s.SPY; g = x.sort_values(ascending=False); print("  quota del vantaggio (somma dei giorni) nei 5 giorni migliori", f"{100*g[:5].sum()/x.sum():.0f}%", "nei 3 mesi migliori", f"{100*x.groupby(x.index.to_period('M')).sum().nlargest(3).sum()/x.sum():.0f}%")
a = pd.concat(S.values()); y = ((1 + a).groupby(a.index.year).prod() - 1) * 100; print(y.round(1).T.to_string())
z = o.oltre.sort_values(ascending=False); print("5 offerte migliori:", f"{100*z[:5].sum()/z.sum():.0f}% del guadagno sommato; vincite su perdite (profit factor) {z[z>0].sum()/-z[z<0].sum():.1f}")
spy12 = R.SPYT / R.SPYT.shift(252) - 1; o["clima"] = [("rialzo" if spy12[e] > .1 else "ribasso" if spy12[e] < -.05 else "laterale") for e in o.entrata]; print(o.groupby("clima").oltre.agg(["count", "mean"]).round(4).to_string())
rng = np.random.default_rng(1); b = rng.choice(o.oltre.values, (20000, len(o))).mean(1); print("media oltre lo SPY, 90% dei ricampionamenti fra", np.quantile(b, [.05, .95]).round(4), "sotto il 5,1% (solo contratto)", (b < .051).mean().round(2))
