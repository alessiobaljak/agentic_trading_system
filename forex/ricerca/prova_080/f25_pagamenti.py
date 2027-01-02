"""Famiglia 25: i giorni di pagamento giapponesi (che finiscono per 5 e 0, e l'ultimo del mese): comprare dollari prima delle 9:55 di Tokyo e venderli subito dopo; netto per coppia, ora e anno."""
from forex.ricerca.prova_080.f19_stadi import *
from forex.ricerca.prova_080.f9_tokyo import gotobi
FTK = DOVE / "min_tk.npz"
def tokyo():
    """Prezzo d'apertura del minuto, ore 8:00-16:00 di Tokyo, coppie con lo yen e qualche altra, per giorno."""
    if FTK.exists(): d = np.load(FTK); return d["X"], list(d["c"])
    cc = [c for c in TUTTE if "JPY" in c] + ["EURUSD", "AUDUSD", "GBPUSD", "NZDUSD", "USDCHF", "USDCAD"]; mm = np.arange(480, 961); ist = (GG.to_numpy("datetime64[ns]")[:, None] + mm[None] * np.timedelta64(60, "s").astype("timedelta64[ns]")) - np.timedelta64(9 * 3600, "s").astype("timedelta64[ns]")
    X = np.full(ist.shape + (len(cc),), np.nan)
    for i, c in enumerate(cc):
        d = ar.minuti(c, ar.STORIA)["o"]; d.index = d.index.as_unit("ns"); X[:, :, i] = d.reindex(ist.ravel()).ffill(limit=3).to_numpy().reshape(ist.shape)
    np.savez(FTK, X=X, c=np.array(cc)); return X, cc
if __name__ == "__main__":
    X, cc = tokyo(); go = gotobi(GG); k = lambda m: m - 480
    def costo(c, a, u, lato):
        j = ix[c]; f = lambda m: prendi(D, posto("TK", m - m % 5))[:, j]; s = lambda m: prendi(sc, posto("TK", m - m % 5))[:, j]; return (f(a) if lato > 0 else f(u)) + s(a) + s(u)
    for c in ("USDJPY", "EURJPY", "AUDJPY", "GBPJPY", "CADJPY", "CHFJPY", "NZDJPY"):
        i = cc.index(c)
        for lato, a, u in ((1, 480, 595), (1, 510, 595), (1, 540, 595), (1, 570, 595), (1, 510, 593), (-1, 595, 600), (-1, 595, 630), (-1, 595, 660), (-1, 595, 720), (-1, 595, 900), (-1, 596, 720), (-1, 598, 720), (-1, 600, 720)):
            x = lato * (X[:, k(u), i] / X[:, k(a), i] - 1); y = x - costo(c, a, u, lato); q = IN & go & np.isfinite(y); r = y[q] * 1e4
            if c != "USDJPY" and (a, u) not in ((510, 595), (595, 720), (595, 900)): continue
            print(c, "compra" if lato > 0 else "vende ", f"{a // 60}:{a % 60:02d}-{u // 60}:{u % 60:02d}", "n", q.sum(), "lordo", round(np.nanmean(x[q]) * 1e4, 2), "netto", round(r.mean(), 2), "Sharpe", round(r.mean() / r.std() * (q.sum() / 5) ** .5, 2), [round(r[GA[q] == b].sum() / 100, 1) for b in range(2016, 2021)], "| altri giorni lordo", round(np.nanmean(x[IN & ~go]) * 1e4, 2), "| 2013-15 lordo", round(np.nanmean(x[~IN & go]) * 1e4, 2))
