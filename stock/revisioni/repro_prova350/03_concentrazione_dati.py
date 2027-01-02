"""Concentrazione, clima di mercato, notti e posizioni piu' grandi, prezzi d'asta contro barre, prezzi mancanti, sensibilita' dei parametri."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, pandas as pd
import base as b
pd.set_option("display.width", 250, "display.max_columns", 40)
t = b.titoli(); notti = pd.DatetimeIndex(sorted(t.g.unique())); c = b.contanti(notti); sp = b.spy(notti); m, _ = b.somma_v0(notti); Y = notti.year
x, s = b.rifai(t, m, c)
k = lambda v: pd.Series(float(v), index=notti); o = b.rifai(t, k(1), c)[0]
u = np.log1p(x); print("quota del guadagno (logaritmi): 5 notti migliori", round(u.nlargest(5).sum() / u.sum(), 3), "10", round(u.nlargest(10).sum() / u.sum(), 3), "| 3 mesi migliori", round(u.groupby(u.index.to_period("M")).sum().nlargest(3).sum() / u.sum(), 3), u.groupby(u.index.to_period("M")).sum().nlargest(5).round(3).to_dict())
uo = np.log1p(o); print("  originale: 5 notti", round(uo.nlargest(5).sum() / uo.sum(), 3), "3 mesi", round(uo.groupby(uo.index.to_period("M")).sum().nlargest(3).sum() / uo.sum(), 3))
for n in (5, 10, 20): print("senza le", n, "notti migliori: V0", round(100 * b.annuo(x.drop(x.nlargest(n).index)), 2), "originale", round(100 * b.annuo(o.drop(o.nlargest(n).index)), 2))
print("10 notti migliori"); w = x.nlargest(12).index; print(pd.DataFrame({"x": x[w], "orig": o[w], "m": m[w], "spy": sp[w]}).round(4).T.to_string())
w = x.nsmallest(8).index; print("8 peggiori"); print(pd.DataFrame({"x": x[w], "orig": o[w], "m": m[w], "spy": sp[w]}).round(4).T.to_string())
# discesa: durata
v = (1 + x).cumprod(); pk = v.cummax(); dd = v / pk - 1; fondo = dd.idxmin(); ini = v[:fondo].idxmax(); rec = v[fondo:][v[fondo:] >= pk[fondo]]
print("discesa", round(100 * dd.min(), 2), "dal", ini.date(), "al", fondo.date(), "recuperata", rec.index[0].date() if len(rec) else "mai"); sotto = (dd < 0).astype(int); g = (sotto == 0).cumsum(); print("periodo piu' lungo sotto il massimo (notti)", int(sotto.groupby(g).sum().max()))
neg = (x - c)[x - c < 0]; print("Sortino", round((x - c).mean() * 252 / (np.sqrt((np.minimum(x - c, 0) ** 2).mean()) * 252 ** .5), 2), "profit factor notti", round(x[x > 0].sum() / -x[x < 0].sum(), 2), "notti in guadagno", round((x > 0).mean(), 3))
# clima: SPY a 200 giorni
y = pd.read_csv(b.DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]; y = y[y.index <= "2024-12-31"]; r60 = (y / y.shift(63) - 1).shift(1).reindex(notti)
cl = pd.Series(np.where(r60 > .05, "rialzo", np.where(r60 < -.05, "ribasso", "laterale")), index=notti)
print("clima (SPY a 63 sedute, +/-5%):", {a: (len(z), round(1e4 * z.mean(), 1), round(1e4 * o[z.index].mean(), 1)) for a, z in x.groupby(cl)}, "pb a notte V0, originale")
nspy = t.groupby("g").nspy.first(); uu = x - c
for n, i in (("tutte", m > 0), ("m>1,5", m > 1.5), ("m=1,9", m >= 1.9)): print("sensibilita' alla notte dello SPY", n, round(np.cov(x[i], nspy[i])[0, 1] / nspy[i].var(), 3), "media notte SPY pb", round(1e4 * nspy[i].mean(), 1))
# posizioni
mm = t.g.map(m).to_numpy(); q = np.floor(mm * 200 / (t.P1 * 1.01)); t["usd"] = q * t.ch * t.lato * t.y.fillna(0); t["m"] = mm; t["q"] = q
print("posizioni senza prezzo il mattino dopo (rendimento messo a zero):", int(t.y0.isna().sum()), t[t.y0.isna()].groupby(t.g.dt.year).size().to_dict(), "| per lato", t[t.y0.isna()].lato.value_counts().to_dict(), "| con m>1,5", int((t.y0.isna() & (t.m > 1.5)).sum()))
print(t[t.y0.isna()][["g", "sim", "lato", "P1", "ch", "giu"]].head(12).to_string())
print("asta e barra oltre 5%:", int(t.prezzo_peggiore.sum()), "| ch sostituita da P1:", int(t.asta_sostituita.sum()), "| notti oltre 30%:", int((t.y.abs() > .3).sum()))
print("quote zero:", int((q == 0).sum()), "| prezzo minimo P1", t.P1.min(), "sotto 5 $:", int((t.P1 < 5).sum()))
z = t.reindex(t.usd.abs().sort_values(ascending=False).index)[["g", "sim", "lato", "P1", "ch", "y0", "y", "yb", "m", "q", "usd"]]; print(z.head(20).round(3).to_string())
print("lato comprato e venduto, dollari l'anno:", (t.groupby("lato").usd.sum() / 1760 * 252).round(0).to_dict(), "senza 2020-21", (t[~t.g.dt.year.isin([2020, 2021])].groupby("lato").usd.sum() / (~Y.isin([2020, 2021])).sum() * 252).round(0).to_dict())
pu = t.groupby("sim").usd.sum().sort_values(); print("primi 10 titoli, quota del guadagno lordo", round(pu.nlargest(10).sum() / t.usd.sum(), 3), pu.nlargest(10).round(0).to_dict())
# taglio delle notti: rendimento per posizione limitato al 20% / 10%
for lim in (.3, .2, .1, .05):
    t["yl"] = t.y.clip(-lim, lim); print("rendimento di ogni titolo limitato a", lim, "V0", round(100 * b.annuo(b.rifai(t, m, c, y="yl")[0]), 2), "orig", round(100 * b.annuo(b.rifai(t, k(1), c, y="yl")[0]), 2))
t["ybb"] = t.yb.where(t.yb.notna(), t.y); xb = b.rifai(t, m, c, y="ybb")[0]; print("con le barre (apertura/chiusura) invece delle aste: V0", round(100 * b.annuo(xb), 2), {a: round(v, 1) for a, v in b.anni(xb).items()})
