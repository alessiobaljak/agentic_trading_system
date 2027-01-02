"""Prova 081, diciassettesimo giro: finestre dentro la settimana secondo la settimana prima, e grandi movimenti di un giorno (borsa, dollaro, valuta) con quello che succede dopo."""
import numpy as np, pandas as pd, contextlib, io, sys
with contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["x", "1"]; from forex.ricerca.prova_081.esplora_9 import scansione, S, F, CAL
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, VAL, prezzi
v = np.where(CAL.dayofweek == 4)[0]; d = scansione(v[1:-1], F, S, 100); d = d[(d.k >= -4) & (d.k <= 0)]; d["giorno"] = d.k.map({-4: "lun", -3: "mar", -2: "mer", -1: "gio", 0: "ven"})
print("settimana", len(d), "sopra 3:", (d.t.abs() > 3).sum(), "attesi", round(len(d) * .0027, 1)); print(d.reindex(d.t.abs().sort_values(ascending=False).index).head(15).round(2).to_string(header=False))
g = np.random.default_rng(81); mx = []
for _ in range(30):
    q = scansione(v[1:-1], {k: np.roll(x, g.integers(200, 1000)) for k, x in F.items()}, S, 100); q = q[(q.k >= -4) & (q.k <= 0) & (q.cond != "sempre")]; mx.append((q.t.abs().max(), (q.t.abs() > 3).sum()))
print("condizioni spostate nel tempo: massimo medio e quanti", np.mean(mx, axis=0).round(2), "90 su 100:", np.quantile([m[0] for m in mx], .9).round(2))
# grandi movimenti: dopo un giorno oltre 2 volte il normale, che cosa fanno le valute in 1, 3, 5, 10 giorni
P = prezzi(11).reindex(CAL); R = []
def t(x): x = x[np.isfinite(x)]; return (len(x), x.mean(), x.mean() / x.std(ddof=1) * np.sqrt(len(x))) if len(x) > 12 else (len(x), 0, 0)
for n, f in F.items():
    f = pd.Series(f, index=CAL); m = f.diff(); s = m / m.rolling(60, min_periods=20).std().shift(1)
    for so in (1.5, 2.5):
        for k, serie in S.items():
            for L in (1, 3, 5, 10):
                r = np.r_[serie[L:] - serie[:-L], np.full(L, np.nan)]; x = (r * np.sign(s.to_numpy()))[(s.abs() > so).to_numpy()]; a = t(x); h = CAL[(s.abs() > so).to_numpy()].year <= 2018; R.append((n, so, k, L, *a, t(x[h])[2], t(x[~h])[2]))
E = P[G10 + ["MXN", "ZAR", "TRY", "PLN", "HUF"]]
for c in E:
    m = E[c].diff(); s = m / m.rolling(60, min_periods=20).std().shift(1)
    for so in (1.5, 2.5):
        for L in (1, 3, 5, 10): x = ((E[c].shift(-L) - E[c]) * 1e4 * np.sign(s))[s.abs() > so].to_numpy(); h = CAL[(s.abs() > so).to_numpy()].year <= 2018; R.append(("sé", so, c, L, *t(x), t(x[h])[2], t(x[~h])[2]))
q = pd.DataFrame(R, columns=["fatto", "soglia", "valuta", "giorni", "n", "media", "t", "t1", "t2"]); print("grandi movimenti", len(q), "sopra 3", (q.t.abs() > 3).sum()); q["min"] = np.where(np.sign(q.t1) == np.sign(q.t2), np.minimum(q.t1.abs(), q.t2.abs()), 0)
print(q.sort_values("min", ascending=False).head(22).round(2).to_string())
