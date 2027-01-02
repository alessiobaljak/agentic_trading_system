"""Revisione della prova 383: buchi, duplicati e coerenza dei dati dentro l'universo delle 150 (2021-2024).

    python3 audits/repro/prova383_dati_2027-01-02.py <cartella>"""
import os, pickle, sys
import numpy as np, pandas as pd
D = sys.argv[1]; c = pickle.load(open(os.path.join(D, "rif", "contesto.pkl"), "rb")); d, U = c["d"], c["U"]; G, N, H = d["G"], d["N"], d["H"]; A = np.zeros((G, N), bool); a, b = np.nonzero(U >= 0); A[a, U[a, b]] = True
date = pd.to_datetime(np.arange(G) + d["t0"], unit="D"); AO = np.repeat(A, 24, 0); anno = np.repeat(date.year.to_numpy(), 24)
for y in range(2021, 2025):
    s = anno == y; q = AO[s]; r = np.asarray(date.year == y); x = A[r]; o, h, l, c_ = (d[k][s] for k in ("op", "hi", "lo", "cl"))
    reg = d["reg"][:H][s].reshape(-1, 24, N).sum(1); f = d["fu"][:H][s]
    print(y, "monete in media", round(float(x.sum(1).mean()), 1), "| ore vuote", round(float((~np.isfinite(o[q])).mean()), 6), "| candele impossibili", int(((h < np.maximum(o, c_)) | (l > np.minimum(o, c_)))[q & np.isfinite(o)].sum()), "| salti di oltre il 50% fra chiusura e apertura", int((np.abs(d["op"][1:][s[1:]] / d["cl"][:-1][s[1:]] - 1) > .5)[q[-(len(s[1:][s[1:]])):]].sum()),
          "| giorni senza regolamenti", int((reg[x] == 0).sum()), "su", int(x.sum()), "| regolamenti fuori da 0/4/8/12/16/20 UTC", int((d["reg"][:H][s] & q)[(np.arange(H)[s] % 4) != 0].sum()), "| funding piu' grande", round(float(np.abs(f[q]).max()), 4), "| volumi o acquisti mancanti", int((~np.isfinite(d["qv"][r][x]) | ~np.isfinite(d["tb"][r][x])).sum()))
print("monete finite nel periodo:", int(((np.isfinite(d["op"]).any(0)) & ~np.isfinite(d["op"][-24:]).any(0)).sum()), "| passate dall'universo", int(A.any(0).sum()))
