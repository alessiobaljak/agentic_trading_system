"""10. Stessa societa' con due simboli (doppioni), titoli vietati ai corti dall'elenco di oggi, conto finale con tutte le correzioni, clima di mercato, condizioni rilette."""
from base import *
a = pd.read_csv(D + "alpaca_titoli_2026-12-24.csv", keep_default_na=False, dtype=str); viet = set(a.symbol[a.easy_to_borrow != "True"]); X, W = {}, {}
V = {"V0": (10, False), "V1": (10, True), "V2": (15, False), "V3": (5, False), "176 (25)": (25, False)}
ys = pd.read_csv(D + "chiuso_yahoo_SPY.csv", index_col=0, parse_dates=True).AdjClose; ys.index = pd.DatetimeIndex(ys.index).tz_localize(None).normalize(); ys = (ys / ys.shift(1) - 1).shift(-1)
for et in FILE:
    Z, w = leggi(et); cal = w.index; W[et] = w; c = tasso(cal); nn = ~cal.year.isin([2020, 2021]); ok = Z.g.eq("2022-10-03") & Z.sim.eq("BHVN"); Z.loc[ok, ["y", "y0", "yb"]] = 0.0
    dp = Z.duplicated(["g", "P1", "ch0"], keep=False) & Z.ch0.notna(); q = Z[dp].sort_values(["g", "P1"]); cop = q.groupby(["g", "P1"]).sim.apply(lambda s: "/".join(sorted(s))); co = cop.value_counts(); print(f"\n==== {et}: righe doppie {dp.sum()} su {len(Z)} ({dp.sum()/2/len(cal):.1f} coppie al giorno), coppie diverse {len(co)}; le prime", co.head(12).to_dict())
    veri = set(co.index[co >= 3]); via = Z.duplicated(["g", "P1", "ch0"], keep="first") & Z.ch0.notna(); Zd = Z[~via].reset_index(drop=True)
    for v, (n, nt) in V.items():
        x, f = conto(Z, scelta(Z, n, netto=nt), n, c=c); y, _ = conto(Zd, scelta(Zd, n, netto=nt), n, c=c); X[et, v] = y; dd = f.duplicated(["g", "P1", "ch"], keep=False); print(f"  {v:9s} BHVN corretta {riga(x)} | anche senza doppioni {riga(y)}", anni(y), f"| righe doppie in mano {dd.sum()}, {f.pl[dd].sum()/300/(len(cal)/252):+.1f} punti l'anno")
    # titoli vietati ai corti: quante volte sarebbero nei primi 10
    for v in ("V0", "V1"):
        n, nt = V[v]; Zl = Zd.copy(); b = Zl.sim.isin(viet); Zl.loc[b, "giu"] = 0.0; f = scelta(Zl, n, netto=nt); s = f[f.lato < 0]; x, f = conto(Zl, f, n, c=c); s = f[f.lato < 0]; print(f"  {v}: senza il divieto dell'elenco di oggi i vietati sarebbero il {100*s.sim.isin(viet).mean():.0f}% dei primi 10 venduti (nella tavola {100*b.mean():.0f}% dei titoli) e il conto {riga(x)}; loro punti l'anno {s.pl[s.sim.isin(viet)].sum()/300/(len(cal)/252):+.1f}")
    # clima: SPY sopra o sotto la media a 200 giorni; mesi buoni e cattivi dello SPY
    p = pd.read_csv(D + "chiuso_yahoo_SPY.csv", index_col=0, parse_dates=True).AdjClose; p.index = pd.DatetimeIndex(p.index).tz_localize(None).normalize(); su = (p > p.rolling(200).mean()).reindex(cal).fillna(True).to_numpy(); m = w.groupby(w.index.to_period("M")).sum()
    for v in ("V0", "V1"): x = X[et, v]; mx = x.groupby(x.index.to_period("M")).sum(); print(f"  {v}: SPY sopra la media a 200 giorni ({su.mean():.0%} delle notti) {100*x[su].mean()*252:.1f} punti l'anno contro SPY {100*w[su].mean()*252:.1f}; sotto {100*x[~su].mean()*252:.1f} contro {100*w[~su].mean()*252:.1f} | mesi SPY in rialzo {100*mx[m > 0].mean():.2f}% contro {100*m[m > 0].mean():.2f}%, in ribasso {100*mx[m <= 0].mean():.2f}% contro {100*m[m <= 0].mean():.2f}%")
w, w2 = W["sviluppo"], W["chiuso"]; con = tasso(w.index); nn = ~w.index.year.isin([2020, 2021]); wy = ys.reindex(w.index).fillna(w); dent = lambda L: (lambda q: q if len(q) >= 2 else L)([s for s in L if abs(s * (len(w) / 252) ** .5) <= 3])
print("\nCondizioni con le due correzioni")
for nome, ww in (("SPY di Alpaca", w), ("SPY di Yahoo", wy)):
    sh = [shp(X["sviluppo", v] - con) for v in V]; shd = [shp(X["sviluppo", v] - ww) for v in V]
    for v in ("V0", "V1", "V2", "V3"):
        x, x2 = X["sviluppo", v], X["chiuso", v]; d, d2 = x - X["sviluppo", "176 (25)"], x2 - X["chiuso", "176 (25)"]; z = x.copy(); z[x.nlargest(10).index] = 0
        a1 = prob(x - con, shp(ww - con) + atteso_massimo(np.std(dent(sh), ddof=1), 6), False)[0]; b1 = {N: round(float(prob(x - ww, atteso_massimo(np.std(dent(shd), ddof=1), N), False)[0]), 4) for N in (6, 10)}
        print(f"  {nome} {v}: 1 {ann(x) > ann(ww) and dis(x) >= dis(ww) and ann(x2) > ann(w2) and dis(x2) >= dis(w2)} | 2 {ann(x[nn]):.1f}/{ann(ww[nn]):.1f} | 3 t {tt(d):.2f}, {25200*d2.mean():+.1f} | 4 {sum(np.prod(1 + x[x.index.year == y]) > np.prod(1 + ww[x.index.year == y]) for y in range(2018, 2025))} | 5 {a1:.4f} e {b1} | 6 senza 10 notti {ann(z):.1f}, peggiore {100*x.min():.1f}")
pd.to_pickle((X, W), "/tmp/claude-0/s/783908924507/scratchpad/r10.pkl")
