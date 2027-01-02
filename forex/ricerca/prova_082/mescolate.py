"""Prova 82: ogni gamba e ogni ricetta contro se stessa spostata nel tempo di un numero a caso di settimane (stessa forma, stesse ore, nessun legame coi prezzi), 300 volte.
Conto semplice: quote volute, tutte le spese e le notti, senza lotti ne' conto composto.  PYTHONPATH=. python3 -m forex.ricerca.prova_082.mescolate"""
import numpy as np
import pandas as pd
from forex.ricerca.prova_082 import ricette as r

if __name__ == "__main__":
    p = r.carica(r.MAGGIORI + r.SIMILI + r.CORONA + r.LONTANE); d, s = r.spese_ore(p); su, giu = r.notti(p); ok = ~np.isnan(p["x"]); x = pd.DataFrame(p["x"]).ffill().to_numpy(); T = len(x); g = p["giorno"]
    rr = np.zeros_like(x); rr[:-1] = np.nan_to_num(x[1:] / x[:-1] - 1); da = int(np.searchsorted(p["t"], pd.Timestamp("2016-01-01"))); settimana = 120; rng = np.random.default_rng(82); gi = pd.factorize(g[da:])[0]
    def sharpe(q):
        j = np.where(np.abs(q).any(0))[0]; q = pd.DataFrame(np.where(ok[:, j], q[:, j], np.nan)).ffill().fillna(0).to_numpy(); dq = np.diff(q, axis=0, prepend=np.zeros((1, len(j))))
        n = (q * rr[:, j] - np.clip(dq, 0, None) * d[:, j] - np.abs(dq) * s[:, j] + np.where(q > 0, q * su[:, j], -q * giu[:, j])).sum(1)[da:]; e = np.bincount(gi, n); return float(e.mean() / e.std() * 260 ** 0.5)
    casi = {f"gamba {k}": v[0](p) for k, v in r.GAMBE.items()} | {f"ricetta {n}": r.voluto(p, w) for n, w in r.RICETTE.items()}
    for nome, q in casi.items():
        vero = sharpe(q); u = np.array([sharpe(np.roll(q, settimana * int(rng.integers(8, T // settimana - 8)), 0) * rng.choice([-1, 1])) for _ in range(300)])
        print(f"{nome}: Sharpe 2016-2020 {vero:.2f}; spostata nel tempo media {u.mean():.2f}, 95 su 100 sotto {np.percentile(u, 95):.2f}, massimo {u.max():.2f}; fanno meglio {int((u >= vero).sum())} su 300", flush=True)
