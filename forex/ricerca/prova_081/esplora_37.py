"""Prova 081, trentasettesimo giro: tutte le misure lente insieme in un modello che impara (retta con freno, alberi), allenato solo sul passato dal 2015 e riallenato ogni sei mesi;
si misura solo fuori dagli anni di allenamento, dal 2017."""
import numpy as np, pandas as pd, contextlib, io, warnings
warnings.filterwarnings("ignore")
from sklearn.ensemble import HistGradientBoostingRegressor
from forex.ricerca.prova_081 import lab, segnali as sg, ricette as rc
from forex.ricerca.prova_081.lab import G10, CAL, prezzi, quote, z, sh, prova
with contextlib.redirect_stdout(io.StringIO()): from forex.ricerca.prova_081.esplora_21 import F as F1
P = prezzi(11); V = lab.vol(); F = dict(F1)
for k in (1, 5, 10, 21, 42, 63, 126, 252): F[f"mom{k}"] = (P - P.shift(k)) / V
for k in (20, 60, 130, 260): F[f"media{k}"] = (P - P.rolling(k).mean()) / V
for a in (1, 3, 5): F[f"valore{a}"] = sg.valore(a)
for k in (5, 21, 63): F[f"borsa{k}"] = sg.borse() - sg.borse().shift(k); F[f"dueanni{k}"] = sg.due_anni() - sg.due_anni().shift(k); F[f"sorprese{k}"] = sg.indice_sorprese(k)
F["interessi"] = sg.interessi()
for m in ("gestori", "veloci", "piccoli"):
    for k in (13, 26, 52): F[f"{m}{k}"] = sg.fondi_giorno(m, lambda t: (t - t.rolling(k, min_periods=13).mean()) / t.rolling(k, min_periods=13).std())
X = {}
for k, f in F.items():
    c = [x for x in G10 if x in f]
    if len(c) >= 5: X[k] = z(f[c]).clip(-3, 3).reindex(index=P.index, columns=G10)
nomi = list(X); A = np.stack([X[k].to_numpy() for k in nomi], axis=2); A = A[P.index >= "2015-01-01"]; I = P.index[P.index >= "2015-01-01"]; print("misure", len(nomi))
def gira(av, tipo, par):
    y = (P[G10].shift(-av) - P[G10]) / V[G10] / np.sqrt(av / 260); y = y.sub(y.mean(axis=1), axis=0).clip(-4, 4).loc[I].to_numpy(); out = pd.DataFrame(0.0, index=I, columns=G10)
    for t0 in pd.date_range("2017-01-01", "2020-07-01", freq="6MS"):
        tr = (I < t0 - pd.Timedelta(days=int(av * 1.5) + 4)); te = (I >= t0) & (I < t0 + pd.DateOffset(months=6)); a, b = A[tr].reshape(-1, len(nomi)), y[tr].ravel(); ok = np.isfinite(b); a, b = a[ok], b[ok]
        if tipo == "retta": a0 = np.nan_to_num(a); w = np.linalg.solve(a0.T @ a0 + par * len(b) * np.eye(len(nomi)), a0.T @ b); pr = np.nan_to_num(A[te]).reshape(-1, len(nomi)) @ w
        else: pr = HistGradientBoostingRegressor(max_depth=3, max_iter=par, learning_rate=.03, min_samples_leaf=300, l2_regularization=50, random_state=81).fit(a, b).predict(A[te].reshape(-1, len(nomi)))
        out.loc[te] = pr.reshape(-1, len(G10))
    return out
R = []
B = rc.fra_valute(sum(rc.fra_valute(f) for f in (rc.fondi(), rc.ritorno(rc.prezzi(11).reindex(rc.GG).ffill()), rc.fiducia())))
for nome, o in [("tre famiglie", B)] + [(f"{t} avanti{a} par{p}", gira(a, t, p)) for a in (5, 10, 21) for t, p in (("retta", .1), ("retta", 1.0), ("alberi", 60), ("alberi", 200))]:
    x = prova(quote(o.reindex(P.index), lisciato=5))["2017":]; R.append({"nome": nome, "netto 2017-20": sh(x), **{str(a): x[str(a)].sum() * 100 for a in range(2017, 2021)}})
print(pd.DataFrame(R).set_index("nome").round(2).to_string())
