"""Prova 081: la ricerca del ciclo del mese rifatta uguale su date finte e su condizioni mescolate. Si prende la finestra migliore prima della fine e la migliore dopo
(tutte le finestre, tutti i gruppi, tutte le condizioni), si sommano e si guarda lo Sharpe annuo; e si prova la scelta fatta su un pezzo di anni sull'altro pezzo."""
import sys
import numpy as np, pandas as pd, contextlib, io
n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
with contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["x", "1"]; from forex.ricerca.prova_081.esplora_9 import S, F, CAL, ult
SP = {"europa3": 2.0, "scandinave": 3.3, "merci": 2.3, "yen": 1.5, "est": 7.0, "emergenti": 7.0, "merci-europa": 2.5, "yen-europa": 2.0, "est-euro": 6.0}
def casi(ult, F, S, prima_dopo):
    """Tutti i casi: matrice mese per caso, al netto della spesa di un giro."""
    N, C = [], []; ks = range(-11, 0) if prima_dopo == "prima" else range(0, 9); pr = np.r_[0, ult[:-1]]
    for k in ks:
        for L in (1, 2, 3, 5):
            if prima_dopo == "prima" and k + L > 0: continue
            j = np.clip(ult + k, 0, len(CAL) - 1); j2 = np.clip(ult + k + L, 0, len(CAL) - 1); q = np.minimum(j, ult)
            for g, s in S.items():
                r = s[j2] - s[j]
                for n_, f in [("sempre", None), *F.items()]:
                    x = r if f is None else r * np.nan_to_num(np.sign(f[q] - f[pr])); N.append((k, L, g, n_)); C.append(x)
    return N, np.nan_to_num(np.array(C)).T, np.array([SP[n_[2]] for n_ in N])
def t(X): return X.mean(0) / X.std(0, ddof=1) * np.sqrt(len(X))
def migliore(ult, F, S, da=None, su=None):
    """Sceglie su un pezzo (da) e misura su un altro (su)."""
    tot = 0; nomi = []; 
    for pd_ in ("prima", "dopo"):
        N, X, sp = casi(ult, F, S, pd_); a = X if da is None else X[da]; tt = t(a); i = np.argmax(np.abs(tt)); x = X[:, i] * np.sign(tt[i]) - sp[i]; nomi.append((*N[i], round(float(tt[i]), 2))); tot = tot + (x if su is None else x[su])
    return tot, nomi
sh = lambda x: x.mean() / x.std(ddof=1) * np.sqrt(12)
x, nomi = migliore(ult, F, S); anni = np.array([CAL[j].year for j in ult]); print("vero:", nomi, "sharpe", round(sh(x), 2), {int(a): int(x[anni == a].sum()) for a in np.unique(anni)})
for da, su, n_ in ((anni <= 2018, anni > 2018, "scelto 2016-2018, misurato 2019-2020"), (anni > 2018, anni <= 2018, "scelto 2019-2020, misurato 2016-2018"), (anni % 2 == 0, anni % 2 == 1, "pari su dispari"), (anni % 2 == 1, anni % 2 == 0, "dispari su pari")):
    y, nm = migliore(ult, F, S, da, su); print(n_, nm, "sharpe", round(sh(y), 2))
g = np.random.default_rng(81); M = {"date finte": [], "condizioni di altri mesi": [], "rendimenti di altri mesi": []}; W = {k: [] for k in M}
d0 = {k: np.r_[0, np.diff(s)] for k, s in S.items()}
for _ in range(n):
    u = ult - g.integers(5, 16, len(ult)); u = np.maximum.accumulate(np.maximum(u, 2)); y, _a = migliore(u, F, S); M["date finte"].append(sh(y)); W["date finte"].append(sh(migliore(u, F, S, anni <= 2018, anni > 2018)[0]))
    F2 = {k: np.roll(np.nan_to_num(f - np.nanmean(f)), int(g.integers(30, len(CAL) - 30))) for k, f in F.items()}; M["condizioni di altri mesi"].append(sh(migliore(ult, F2, S)[0]))
    b = g.integers(0, len(CAL) - 15, len(CAL) // 15 + 1); ix = np.concatenate([np.arange(i, i + 15) for i in b])[:len(CAL)]; S2 = {k: np.cumsum(np.nan_to_num(v)[ix]) for k, v in d0.items()}; M["rendimenti di altri mesi"].append(sh(migliore(ult, F, S2)[0]))
for k, v in M.items(): v = np.array(v); print(k, n, "media", v.mean().round(2), "95 su 100", np.quantile(v, .95).round(2), "massimo", v.max().round(2), "quante battono il vero", int((v >= sh(x)).sum()))
print("date finte, scelto 2016-2018 e misurato 2019-2020: media", np.mean(W["date finte"]).round(2), "95 su 100", np.quantile(W["date finte"], .95).round(2))
# il ciclo del mese scelto (europa, borsa: due giorni prima, sei dopo) nella stessa misura
N1, X1, s1 = casi(ult, F, S, "prima"); N2, X2, s2 = casi(ult, F, S, "dopo"); i, j = N1.index((-2, 2, "europa3", "borsa")), N2.index((0, 5, "europa3", "borsa")); y = X1[:, i] - s1[i] - X2[:, j] - s2[j]; print("ciclo scelto nella stessa misura: sharpe", round(sh(y), 2), "date finte sopra:", int((np.array(M["date finte"]) >= sh(y)).sum()), "su", n)
