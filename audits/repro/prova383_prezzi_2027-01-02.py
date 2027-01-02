"""Revisione della prova 383: i prezzi veri 0, 1, 2, 5, 15, 30 minuti dopo ogni ora, dai minuti di casa e da quelli scaricati (`prova383_minuti`).

    python3 audits/repro/prova383_prezzi_2027-01-02.py <cartella>      # scrive <cartella>/dopo.npz: m0 m1 m2 m5 m15 m30 (ore x monete) e fonte (giorni x monete: 1 casa, 2 scaricati)"""
import os, sys, time
sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from research.src import lettori as le
D = sys.argv[1]; z = np.load(os.path.join(D, "lieve.npz"), allow_pickle=True); nomi = [str(x) for x in z["nomi"]]; t0 = int(z["t0"]); amm = z["amm"]; G, N = amm.shape; date = pd.to_datetime(np.arange(G) + t0, unit="D"); mesi = date.strftime("%Y-%m").to_numpy()
K = (0, 1, 2, 5, 15, 30); V = {k: np.full((G * 24, N), np.nan, np.float32) for k in K}; fonte = np.zeros((G, N), np.int8); t = time.time()
for j in np.flatnonzero(amm[date.year >= 2021].any(0)):
    base = nomi[j].partition("_prima_del_")[0]; _, da, al = le._base(nomi[j])
    for m in np.unique(mesi[amm[:, j] & np.asarray(date.year >= 2021)]):
        pezzi = []; p = os.path.join(D, "minuti", f"{base}-{m}.npz")
        if os.path.exists(p): y = np.load(p); x = y["x"][:, :, :4]; g = np.arange(len(x)) + int(y["g0"]); q = (g >= da) & (g < al); pezzi.append((g[q], x[q], 2))
        r = le.minuti(nomi[j], m)
        if r is not None: pezzi.append((*r, 1))               # quelli di casa per ultimi: dove ci sono valgono loro
        for g, x, f in pezzi:
            i = np.asarray(g) - t0; ok = (i >= 0) & (i < G); i, x = i[ok], x[ok]
            for k in K: V[k][(i[:, None] * 24 + np.arange(24)).ravel(), j] = x[:, k::60, 0].reshape(-1)
            fonte[i, j] = f
for k in K: V[k][~(V[k] > 0)] = np.nan
np.savez(os.path.join(D, "dopo.npz"), fonte=fonte, **{f"m{k}": v for k, v in V.items()})
for y in range(2021, 2025):
    s = np.asarray(date.year == y); a = amm[s]; print(y, "casa", round(float((fonte[s][a] == 1).mean()), 3), "scaricati", round(float((fonte[s][a] == 2).mean()), 3), flush=True)
print(round(time.time() - t), "s")
