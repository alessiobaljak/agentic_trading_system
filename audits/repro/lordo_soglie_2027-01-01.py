"""Quanto valgono le posizioni rispetto al conto, ora per ora, 4 gennaio 2021 - 13 dicembre 2026, per le tre candidate al conto vero a 200% e a 300%.
Ingredienti (pesi, prezzi orari relativi) di `soglie_2027-01-01.py`; uso: python3 lordo_soglie_2027-01-01.py <cartella con f5.pkl e g1.pkl>.
«Quanto manca» = di quanto devono muoversi contro TUTTE le posizioni insieme perché resti solo il margine di mantenimento (2,5% del valore delle posizioni, prudente per monete medie)."""
import datetime as dt, pickle, sys
from pathlib import Path
import numpy as np
D = Path(sys.argv[1]); P = {}
for f in ("f5.pkl", "g1.pkl"):
    P.update(pickle.load(open(D / f, "rb")))
giorno = lambda g: (dt.date(1970, 1, 1) + dt.timedelta(days=int(g))).isoformat()
print("strategia leva | lordo massimo | quando | ore oltre 400% | ore oltre 500% | lordo mediano | manca al peggio | manca in mediana | valore del conto dal lunedì in quell'ora")
for n in ("F5", "F5T", "F5T50", "G1"):
    for L in (1.0, 1.5):
        if (n, L) not in P:
            print(n, L, "manca"); continue
        p = P[(n, L)]; r, q, c = [], [], []
        for k in range(p["n"]):
            if int(p["day0"][k]) > 20800: break
            w = np.asarray(p["w"][k]); C = np.asarray(p["C"][k]); v = 1 + (C - 1) @ w - p["sp_n"][k]
            r.append((C @ np.abs(w)) / v); c.append(v); q += [(int(p["day0"][k]), h) for h in range(len(v))]
        r, c = np.concatenate(r), np.concatenate(c); i = int(np.argmax(r)); m = 1 / r - 0.025
        print(f"{n} {int(200 * L)}% | {r[i]:.0%} | {giorno(q[i][0] + q[i][1] // 24)} ora {q[i][1] % 24} | {(r > 4).sum()} | {(r > 5).sum()} | {np.median(r):.0%} | {m.min():.1%} | {np.median(m):.0%} | {c[i]:.2f}")
