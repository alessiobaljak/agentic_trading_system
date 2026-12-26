"""9. BHVN del 3/10/2022 (falso guadagno), doppioni, numero di titoli vicino a 10, scarto, commissione, soglia del -7%, interessi veri, SPY da un'altra fonte, probabilita' corrette."""
from base import *
S, F_, W = pd.read_pickle("/tmp/claude-0/s/783908924507/scratchpad/r1.pkl")
V = {"V0": (10, False), "V1": (10, True), "V2": (15, False), "V3": (5, False), "176 (25)": (25, False), "194 V0 (25 netto)": (25, True)}; X = {}
for et in FILE:
    Z, w = leggi(et); cal = w.index; c = tasso(cal); cv = tasso(cal, True); nn = ~cal.year.isin([2020, 2021]); y = pd.read_csv(D + "chiuso_yahoo_SPY.csv", index_col=0, parse_dates=True); col = [k for k in y.columns if "dj" in k.lower() and "lose" in k.lower()]; print(f"\n===== {et}: SPY Alpaca {riga(w)}", col)
    if col: a = y[col[0]].astype(float); a.index = pd.DatetimeIndex(a.index).tz_localize(None).normalize(); r = (a / a.shift(1) - 1).shift(-1).reindex(cal); print("   SPY Yahoo sugli stessi giorni", riga(r.dropna()), "giorni", r.notna().sum(), "scarto giornaliero massimo %.2f%%" % (100 * (r - w).abs().max()))
    ok = Z.g.eq("2022-10-03") & Z.sim.eq("BHVN"); print("   BHVN 3/10/2022 nella tavola:", Z.loc[ok, ["y", "yb", "P1", "ch0"]].round(3).values.tolist()); Zc = Z.copy(); Zc.loc[ok, ["y", "y0", "yb"]] = 0.0
    for v, (n, nt) in V.items():
        x, _ = conto(Z, scelta(Z, n, netto=nt), n, c=c); xc, f = conto(Zc, scelta(Zc, n, netto=nt), n, c=c); X[et, v] = xc; print(f"   {v:18s} {riga(x)} | BHVN corretta {riga(xc)}" + (f" senza 2020-21 {ann(xc[nn]):.2f}%, 2022 {anni(xc)[2022]}" if et == "sviluppo" else "") + f" | interessi veri {riga(xc - c / 2 + cv / 2)}")
    for v in ("V0", "V1"):
        n, nt = V[v]; f = scelta(Zc, n, netto=nt); dp = f.duplicated(["g", "P1", "ch"], keep=False); c2 = f[dp].sort_values(["g", "P1"]); print(f"   {v} doppioni (stesso giorno, stesso prezzo): {dp.sum()}", c2.groupby("g").sim.apply(lambda s: "/".join(s)).value_counts().head(6).to_dict())
        for k in (6, 7, 8, 9, 10, 11, 12, 13, 14): x, _ = conto(Zc, scelta(Zc, k, netto=nt), k, c=c); print(f"     {k} per lato {riga(x)}" + (f" senza 2020-21 {ann(x[nn]):.1f}%" if et == "sviluppo" else ""))
        f = scelta(Zc, n, netto=nt)
        for e in (0, .5, 1, 1.5, 2, 3, 4, 5): x, _ = conto(Zc, f, n, c=c, entra=e * 1e-4, esce=e * 1e-4); print(f"     scarto {e} punti base per lato {riga(x)}" + (f" senza 2020-21 {ann(x[nn]):.1f}%" if et == "sviluppo" else "") + f" SPY {ann(w):.1f}%")
        for az in (.0034, .0052, .0065): x, _ = conto(Zc, scelta(Zc, n, netto=nt, az=az), n, c=c, az=az); print(f"     commissione {az} $ {riga(x)}")
        for ss in (-.05, -.056, -.063, -.077, -.084, -.10): x, _ = conto(Zc, scelta(Zc, n, netto=nt, ssr=ss), n, c=c); print(f"     divieto sotto {100*ss:.1f}% {riga(x)}")
        x, _ = conto(Zc, scelta(Zc, n, K=1e5, netto=nt), n, K=1e5, c=c); print(f"     100.000 $ {riga(x)}")
pd.to_pickle(X, "/tmp/claude-0/s/783908924507/scratchpad/r9.pkl")
w, w2 = W["sviluppo"], W["chiuso"]; con = tasso(w.index); nn = ~w.index.year.isin([2020, 2021]); nomi = ["V0", "V1", "V2", "V3", "176 (25)"]; T_ = {v: X["sviluppo", v] for v in V}
sh = [shp(T_[v] - con) for v in nomi]; shd = [shp(T_[v] - w) for v in nomi]; dent = lambda L: (lambda q: q if len(q) >= 2 else L)([s for s in L if abs(s * (len(w) / 252) ** .5) <= 3])
print("\nCondizione 5 con BHVN corretta; Sharpe della differenza", np.round(shd, 3))
for v in ("V0", "V1"):
    x = T_[v]; a = prob(x - con, shp(w - con) + atteso_massimo(np.std(dent(sh), ddof=1), 6), False)[0]; b = {N: round(float(prob(x - w, atteso_massimo(np.std(dent(shd), ddof=1), N), False)[0]), 4) for N in (4, 6, 8, 10, 15, 25)}; z = x.copy(); z[x.nlargest(10).index] = 0; d = x - T_["176 (25)"]
    print(v, "prima %.4f, seconda per numero di versioni" % a, b, "| senza lo sconto %.3f" % prob(x - w, 0, False)[0], "| con dispersione di tutte e 5 %.4f" % prob(x - w, atteso_massimo(np.std(shd, ddof=1), 6), False)[0], "| senza 10 notti %.2f" % ann(z), "| t contro 176 %.2f" % tt(d), "| anni sopra", [y for y in range(2018, 2025) if np.prod(1 + x[x.index.year == y]) > np.prod(1 + w[w.index.year == y])], "| t semplice contro SPY %.2f, 2025-26 %.2f" % (tt(x - w), tt(X["chiuso", v] - w2)))
d = X["sviluppo", "V1"] - X["sviluppo", "V0"]; d2 = X["chiuso", "V1"] - X["chiuso", "V0"]; print("V1 meno V0: t %.2f e %.2f" % (tt(d), tt(d2)), "legame giornaliero %.2f" % X["sviluppo", "V1"].corr(X["sviluppo", "V0"]))
d = X["sviluppo", "V1"] - X["sviluppo", "194 V0 (25 netto)"]; d2 = X["chiuso", "V1"] - X["chiuso", "194 V0 (25 netto)"]; print("V1 contro la stessa regola a 25: t %.2f, 2025-26 %+.1f punti (t %.2f)" % (tt(d), 25200 * d2.mean(), tt(d2)))
