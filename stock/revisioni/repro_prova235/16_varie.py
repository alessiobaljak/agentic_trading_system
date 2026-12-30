"""Passo 16: sconto con e senza V3, finestre di due anni, impronte dei file, conti del rimescolamento consegnato. Uso: python3 16_varie.py"""
import sys, hashlib; sys.dont_write_bytecode = True
import motore as m, pandas as pd, numpy as np
sys.path.insert(0, "/home/user/agentic_trading_system"); from stock.ricerca.prova_018.conto import sharpe_corretto
from scipy import stats
d = pd.read_csv(m.R / "prova_235" / "serie_giornaliere.csv", parse_dates=["data"]).set_index("data"); y = {v: d[v] - d.SPY for v in ("V1", "V2", "V3")}
n, N = m.nw(y["V1"]); f = lambda vs, k: sharpe_corretto(m.sh(y["V1"]), min(n, N), stats.skew(y["V1"], bias=False), stats.kurtosis(y["V1"], bias=False) + 3, vs, k)
print("2b con le tre versioni", round(f([m.sh(q) for q in y.values()], 3), 3), "| con le sole V1 e V2", round(f([m.sh(y["V1"]), m.sh(y["V2"])], 2), 3)); print("oscillazione annua della differenza V1-SPY", round(y["V1"].std() * 252**.5, 4), "media annua", round(y["V1"].mean() * 252, 4))
R = []
for i in range(0, len(d) - 504, 5): w = d.iloc[i:i + 504]; a, b = m.mis(w.V1), m.mis(w.SPY); R.append((a["tot"] > b["tot"], a["disc"] >= b["disc"] - 1e-9))
R = np.array(R); print("finestre di due anni (sovrapposte, 2016-2024): V1 rende di piu'", R[:, 0].mean().round(2), "discesa non peggiore", R[:, 1].mean().round(2), "tutte e due", R.all(1).mean().round(2))
q = m.R / "prova_235"; print("impronta codice", hashlib.sha256(b"".join((q / x).read_bytes() for x in ("dati.py", "segnale.py", "prova.py"))).hexdigest()[:12], "in varianti.csv", pd.read_csv(q / "varianti.csv").codice.unique()); print("cartella della prova", sorted(x.name for x in q.iterdir()))
r = pd.read_csv(q / "rimescolati.csv"); print("rimescolati consegnati: cond1", r.cond1.sum(), "2a", (r.prob_battere_spy >= .8).sum(), "2b", (r.prob_differenza >= .8).sum(), "criterio", r.criterio.sum(), "massimo", round(100 * r.totale.max(), 1))
