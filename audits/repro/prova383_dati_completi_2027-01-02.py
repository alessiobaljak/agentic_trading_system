"""Revisione della prova 383: i dati completi presi dalla cartella della sessione principale (premio e pronti, solo fino al 31 dicembre 2024) e il confronto con quelli scaricati da solo.

    python3 audits/repro/prova383_dati_completi_2027-01-02.py <cartella> <premio_extra>      # scrive premio_extra.npy e pronti_extra.npy (pannello intero, i buchi riempiti)"""
import os, sys, zipfile
sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from pathlib import Path
from research.src import lettori as le
D, X = sys.argv[1], Path(sys.argv[2]); p = le.giornaliere(); nomi, t0 = list(p["simboli"]), int(p["t0"]); G, N = p["close"].shape; P = le.premio_orario(p).astype(np.float32); V = np.asarray(le.volume_a_pronti(p), float); amm = np.load(os.path.join(D, "lieve.npz"), allow_pickle=True)["amm"]
def leggi(f):
    z = zipfile.ZipFile(f); d = pd.read_csv(z.open(z.namelist()[0]), header=None, low_memory=False); return d if str(d.iloc[0, 0]).isdigit() else d.iloc[1:]
P0, V0 = P.copy(), V.copy(); messi = [0, 0]; chiusi = 0
for j, n in enumerate(nomi):
    b = n.partition("_prima_del_")[0]; _, da, al = le._base(n)
    for quale, sotto, u, A in ((0, "premio_mesi", 3_600_000, P), (1, "spot", 86_400_000, V)):
        for f in sorted((X / b / sotto).glob("*.zip")) if (X / b / sotto).exists() else []:
            if f.stem[-7:] > "2024-12": chiusi += 1; continue                       # il periodo chiuso non si apre, nemmeno qui
            d = leggi(f); ms = d[0].astype(np.int64).to_numpy(); ms = np.where(ms > 10 ** 14, ms // 1000, ms); i = ms // u - t0 * (24 if quale == 0 else 1); v = d[4 if quale == 0 else 7].astype(float).to_numpy(); g = ms // 86_400_000
            k = (i >= 0) & (i < len(A)) & (g >= da) & (g < al); i, v = i[k], v[k]; vuoto = ~np.isfinite(A[i, j]); A[i[vuoto], j] = v[vuoto]; messi[quale] += int(vuoto.sum())
np.save(os.path.join(D, "premio_extra.npy"), P); np.save(os.path.join(D, "pronti_extra.npy"), V); print("valori aggiunti: premio", messi[0], "pronti", messi[1], "file dal 2025 non aperti", chiusi)
M = np.load(os.path.join(D, "premio_pieno.npy")); Q = np.load(os.path.join(D, "pronti_pieno.npy")); Q = np.where(np.isfinite(V0), V0, Q); amO = np.repeat(amm, 24, 0)
for nome, a, b, q, casa in (("premio", P, M, amO, P0), ("pronti", V, Q, amm, V0)):
    e = np.isfinite(a) & np.isfinite(b) & q; print(nome, "fra le monete ammesse: uguali entro 1e-7 relativo", float((np.abs(a[e] - b[e]) <= 1e-7 * np.maximum(np.abs(b[e]), 1e-3)).mean()), "solo loro", int((np.isfinite(a) & ~np.isfinite(b) & q).sum()), "solo miei", int((np.isfinite(b) & ~np.isfinite(a) & q).sum()), "di casa", int((np.isfinite(casa) & q).sum()), "ancora vuoti", int((~np.isfinite(a) & q).sum()))
date = pd.to_datetime(np.arange(G) + t0, unit="D"); man = amm & (np.isfinite(P).reshape(G, 24, N).sum(1) < 20); mv = amm & ~(V > 0); print("manca ancora, premio:", {y: round(float(man[date.year == y].sum() / amm[date.year == y].sum()), 4) for y in range(2021, 2025)}, "pronti:", {y: round(float(mv[date.year == y].sum() / amm[date.year == y].sum()), 4) for y in range(2021, 2025)})
d_ = np.flatnonzero(((np.isfinite(M) & ~np.isfinite(P)) & amO).any(0)); print("monete dove i miei ne hanno di piu'", [nomi[j] for j in d_][:12])
