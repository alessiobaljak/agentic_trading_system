"""1. V0-V3 rifatte e confrontate giorno per giorno con la serie salvata; condizioni 1-6."""
from base import *
S0 = pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/prova_197/risultati/serie.csv.gz", index_col=[0, 1, 2]).rendimento
V = {"V0": (10, False), "V1": (10, True), "V2": (15, False), "V3": (5, False), "176 (25)": (25, False)}; S, F, W = {}, {}, {}
for et in FILE:
    Z, w = leggi(et); W[et] = w; print(et, len(Z), Z.g.nunique(), "SPY", riga(w), anni(w), "doppioni", Z.duplicated(["g", "sim"]).sum())
    for v, (n, nt) in V.items():
        f = scelta(Z, n, netto=nt); x, f = conto(Z, f, n); S[et, v], F[et, v] = x, f; s = S0[et, v]; s.index = pd.to_datetime(s.index)
        print(f"  {v:9s}", riga(x), "peggiore %.2f" % (100 * x.min()), anni(x), "scarto max dalla serie salvata %.1e" % np.abs(x - s.reindex(x.index)).max(), len(x) == len(s))
pd.to_pickle((S, F, W), "/tmp/claude-0/s/783908924507/scratchpad/r1.pkl")
x0 = {v: S["sviluppo", v] for v in V}; w, w2 = W["sviluppo"], W["chiuso"]; con = tasso(w.index); nn = ~w.index.year.isin([2020, 2021])
print("senza 2020-21: SPY %.2f" % ann(w[nn]))
sh = [shp(x0[v] - con) for v in V]; shd = [shp(x0[v] - w) for v in V]; print("Sharpe oltre interessi", np.round(sh, 3), "oltre SPY", np.round(shd, 3), "t", np.round([tt(x0[v] - w) for v in V], 2))
for v in ("V0", "V1", "V2", "V3"):
    x, x2 = S["sviluppo", v], S["chiuso", v]; d, d2 = x - x0["176 (25)"], x2 - S["chiuso", "176 (25)"]; f = F["sviluppo", v]
    su = [y for y in range(2018, 2025) if np.prod(1 + x[x.index.year == y]) > np.prod(1 + w[w.index.year == y])]; z = x.copy(); z[x.nlargest(10).index] = 0; t = f.groupby("sim").pl.sum().sort_values(ascending=False)
    # condizione 5: (a) contro lo Sharpe dello SPY piu' il massimo atteso di 6 versioni; (b) sulla differenza dallo SPY
    def dentro(L, n=len(w)): q = [s for s in L if abs(s * (n / 252) ** .5) <= 3]; return q if len(q) >= 2 else L
    a, ne = prob(x - con, shp(w - con) + atteso_massimo(np.std(dentro(sh), ddof=1), 6), False); b, nb = prob(x - w, atteso_massimo(np.std(dentro(shd), ddof=1), 6), False); a1, _ = prob(x - con, shp(w - con) + atteso_massimo(np.std(dentro(sh), ddof=1), 6)); b1, _ = prob(x - w, atteso_massimo(np.std(dentro(shd), ddof=1), 6))
    print(v, "| 1:", ann(x) > ann(w), dis(x) >= dis(w), ann(x2) > ann(w2), dis(x2) >= dis(w2), "| 2: %.2f contro %.2f" % (ann(x[nn]), ann(w[nn])), "| 3: t %.2f, 2025-26 %+.1f" % (tt(d), 25200 * d2.mean()), "| 4:", su, "| 5: %.4f e %.4f (giorni efficaci %d e %d su %d; col tetto %.4f e %.4f)" % (a, b, ne, nb, len(x), a1, b1), "| 6: senza 10 notti %.2f; %s %.1f%%; peggiore %.2f" % (ann(z), t.index[0], 100 * t.iloc[0] / t.sum(), 100 * x.min()))
    # sensibilita' del conto delle versioni
    print("    prob (b) con N versioni:", {N: round(prob(x - w, atteso_massimo(np.std(dentro(shd), ddof=1), N), False)[0], 3) for N in (1.0001, 2, 4, 6, 10, 25, 50, 300)}, " V con tutte e 5 senza esclusioni:", round(prob(x - w, atteso_massimo(np.std(shd, ddof=1), 6), False)[0], 3))
