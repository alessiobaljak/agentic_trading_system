"""Prova 081: il ciclo del mese con la borsa, stessa ricerca (1-3 giorni prima, 2-8 dopo, tre gruppi, due scale: 126 versioni) su 1) borse di altri periodi, 2) fine mese spostata."""
import sys
import numpy as np, pandas as pd
GIRI = int(sys.argv[1]) if len(sys.argv) > 1 else 300
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import lab, ricette as rc
from forex.ricerca.prova_081.lab import CAL, sh
m = lab.mercato(11); r = m["avanti"][lab.G10].to_numpy(); co = m["costo"][lab.G10].to_numpy(); it, mg = m["interesse"][lab.G10].to_numpy(), m["margine"][lab.G10].to_numpy(); manca, n = (x.to_numpy() for x in rc.posti()); GR = {"europa3": [0, 1, 3], "europa5": [0, 1, 3, 7, 8], "nove": list(range(9))}
c = np.log(ar.indici()["USD"].dropna()).reindex(pd.bdate_range("2014-11-03", ar.FINE)).ffill(); g0 = c.index; mesi = CAL.to_period("M")
def netto(s, g): w = np.zeros_like(r); w[:, g] = s[:, None] / len(g); return (w * (r + it) + np.abs(w) * mg).sum(1) - (np.abs(np.diff(w, axis=0, prepend=0)) * co).sum(1)
def scan(c, sposta=0):
    """Tutte le versioni; sposta = la fine del mese finta è tanti giorni di scambio prima di quella vera."""
    v = c.reindex(CAL - pd.Timedelta(days=1), method="ffill").to_numpy(); u = np.where((manca == 0) & ~rc.feste_di_londra(CAL))[0] - sposta; u = u[u >= 0]; N = len(CAL); pos = np.full(N, 99); prec = np.full(N, -1); base = np.full(N, np.nan); chiuso = np.full(N, np.nan); dopo = np.full(N, 99)
    for a, b in zip(u[:-1], u[1:]):
        va, vb = v[min(a + 1, N - 1)], v[min(b + 1, N - 1)]; base[a + 1:b + 1] = v[a + 1:b + 1] - va; pos[a + 1:b + 1] = b - np.arange(a + 1, b + 1); e = min(b + 11, N); chiuso[b + 1:e] = vb - va; dopo[b + 1:e] = np.arange(1, e - b)
    a = u[0]; base[:a + 1] = np.nan_to_num(v[:a + 1] - v[0]); pos[:a + 1] = a - np.arange(a + 1); out = {}
    for sc in (.005, .02):
        for pr in (1, 2, 3):
            for d in range(2, 9):
                s = np.where((pos >= 1) & (pos <= pr), np.clip(base / sc, -1, 1), 0) - np.where(pos == 0, np.clip(base / sc, -1, 1), 0) - np.where((dopo <= d) & (pos > pr), np.clip(chiuso / sc, -1, 1), 0); s = np.nan_to_num(s)
                for gn, g in GR.items(): out[(sc, pr, d, gn)] = netto(s, g)
    return out
def sint(o): x = np.array([sh(pd.Series(y)) for y in o.values()]); return x.max(), x.mean(), (x > 0).mean(), list(o)[int(x.argmax())]
V = scan(c); a = sint(V); print("vero: migliore", round(a[0], 2), a[3], "media delle 126", round(a[1], 2), "positive", a[2])
an = CAL.year.to_numpy(); A = {k: [y[an == z].sum() > 0 for z in range(2016, 2021)] for k, y in V.items()}; print("versioni con tutti gli anni in guadagno:", sum(all(x) for x in A.values()), "su", len(A))
print("fine mese spostata di tanti giorni prima:"); print({d: tuple(np.round(sint(scan(c, d))[:2], 2)) for d in range(4, 18)})
g = np.random.default_rng(81); R = []; rb = c.diff().fillna(0).to_numpy()
for i in range(GIRI):
    k = int(g.integers(40, len(rb) - 40)); R.append(sint(scan(pd.Series(np.cumsum(np.roll(rb, k)), index=g0)))[:2])
R = np.array(R); print("borsa di altri periodi: migliore media", R[:, 0].mean().round(2), "95 su 100", np.quantile(R[:, 0], .95).round(2), "99", np.quantile(R[:, 0], .99).round(2), "max", R[:, 0].max().round(2), "| media delle 126: media", R[:, 1].mean().round(2), "95", np.quantile(R[:, 1], .95).round(2), "max", R[:, 1].max().round(2))
# borsa con segno a caso mese per mese, e date vere: quanto viene dal solo calendario
S = []
for i in range(GIRI):
    q = pd.Series(rb, index=g0); seg = pd.Series(g.choice([-1, 1], 200), index=pd.period_range("2014-11", periods=200, freq="M")); S.append(sint(scan(pd.Series((q.to_numpy() * seg.reindex(g0.to_period("M")).to_numpy()).cumsum(), index=g0)))[:2])
S = np.array(S); print("sopra il vero (migliore, media):", int((R[:, 0] >= a[0]).sum()), int((R[:, 1] >= a[1]).sum()), "| segno a caso:", int((S[:, 0] >= a[0]).sum()), int((S[:, 1] >= a[1]).sum()), "su", GIRI); print("segno della borsa tirato a caso ogni mese: migliore media", S[:, 0].mean().round(2), "95", np.quantile(S[:, 0], .95).round(2), "99", np.quantile(S[:, 0], .99).round(2), "max", S[:, 0].max().round(2))
# la versione scelta ogni anno solo sugli anni prima, dal 2017
Y = pd.DataFrame({str(k): v for k, v in V.items()}, index=CAL); w = []
for y in range(2017, 2021): p = Y[Y.index.year < y]; k = (p.mean() / p.std()).idxmax(); w.append(Y.loc[str(y), k]); print("scelta per il", y, k, "rende", round(w[-1].sum() * 100, 2), "media di tutte", round(Y.loc[str(y)].sum().mean() * 100, 2))
print("Sharpe 2017-2020 scegliendo solo sul passato:", round(sh(pd.concat(w)), 2), "| anni per versione, quota in guadagno:", {y: round(float((Y.loc[str(y)].sum() > 0).mean()), 2) for y in range(2016, 2021)})
