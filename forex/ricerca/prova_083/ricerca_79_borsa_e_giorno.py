"""Ricerca 79: la borsa americana dei giorni prima dice dove va il dollaro in altri momenti del mese, o dopo la Fed, oltre alla fine del mese? 2015-2020, paniere dell'Europa e delle sei; scadenze delle opzioni; fine trimestre."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.comune import lab, volat
L = lab(9); g = L.g; v = volat(L); da, fi = rc.dal_fondo(g); u = np.log(ar.indici().USD.dropna()).reindex(g, method="ffill").to_numpy(); B = {n: np.concatenate([[0], np.cumsum(((-L.F[c] / v[c]).clip(-6, 6).mean(axis=1)).fillna(0).to_numpy())]) for n, c in {"EUROPA": rc.EUROPA, "SEI": rc.PAESI}.items()}; R = []
t = lambda r: r.mean() / r.std() * np.sqrt(len(r))
slot = [("fine", k) for k in range(-10, 0)] + [("inizio", k) for k in range(1, 13)]
for tipo, k in slot:
    i = np.flatnonzero((fi if tipo == "fine" else da) == k); i = i[(g[i] >= pd.Timestamp("2014-12-15")) & (i + 8 < len(g))]; i = i[np.isfinite(u[i - 21])]
    for pas in (1, 5, 10, 20):
        m = u[i - 1] - u[i - 1 - pas]; m = np.clip(m / m.std(), -2, 2)
        for h in (3, 5, 7):
            for n, c in B.items(): r = m * (c[i + h] - c[i]); a = g[i].year; R.append((tipo, k, pas, h, n, round(t(r), 1), round(t(r[a <= 2017]), 1), round(t(r[a > 2017]), 1)))
d = pd.DataFrame(R, columns="da giorno borsa_giorni tenuta paniere t t15_17 t18_20".split()); print(len(d)); d["k"] = np.where(np.sign(d.t15_17) == np.sign(d.t18_20), d[["t15_17", "t18_20"]].abs().min(axis=1), 0); print(d.sort_values("k", ascending=False).head(22).to_string())
x = ar.riunioni(); F = g.searchsorted(pd.DatetimeIndex(sorted(x[x.banca == "FED"].data))); F = F[F + 8 < len(g)]
for pas in (5, 10, 20, 30): m = u[F] - u[F - pas]; m = np.clip(m / m.std(), -2, 2); print("dopo la Fed per la borsa dei", pas, "giorni prima:", {n: round(t(m * (c[F + 8] - c[F + 1])), 1) for n, c in B.items()})
i = np.flatnonzero(fi == -4); i = i[(g[i] >= pd.Timestamp("2014-12-15")) & (i + 12 < len(g))]; z = np.array([np.clip((u[j - 1] - u[j - int(da[j])]) / .035, -2, 2) for j in i]); q = np.isin(g[i].month, (3, 6, 9, 12))
for n, c in B.items(): y = c[i + 3] - c[i]; w = c[i + 9] - c[i + 3]; print(n, "coperture: fine trimestre", round(t((z * y)[q]), 1), round((z * y)[q].mean(), 2), "altri mesi", round(t((z * y)[~q]), 1), round((z * y)[~q].mean(), 2), "| ritorno: fine trimestre", round(t((z * w)[q]), 1), round((z * w)[q].mean(), 2), "altri", round(t((z * w)[~q]), 1), round((z * w)[~q].mean(), 2))
