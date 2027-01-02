"""Prova 081, quarantasettesimo giro: per ogni data fissa, le finestre che vanno bene in metà degli anni vanno bene anche nell'altra metà? (legame fra i t delle due metà, e quanto rendono
nella seconda le migliori della prima)"""
import numpy as np, pandas as pd, contextlib, io, sys
with contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["x", "1"]; from forex.ricerca.prova_081.mescolati_1 import casi, S, F, CAL, ult, t
from forex.ricerca import anni_di_ricerca as ar
mesi = pd.period_range("2016-01", CAL[-1].to_period("M"), freq="M"); idx = lambda d: int(CAL.searchsorted(pd.Timestamp(d)))
def ennesimo(m, g, n): d = pd.date_range(m.start_time, m.end_time.normalize()); d = d[d.dayofweek == g]; return d[n - 1]
date = {"fine mese": ult} | {f"giorno {k}": [idx(m.start_time + pd.Timedelta(days=k - 1)) for m in mesi] for k in (5, 10, 15, 20, 25)} | {"primo venerdì": [idx(ennesimo(m, 4, 1)) for m in mesi], "terzo venerdì": [idx(ennesimo(m, 4, 3)) for m in mesi], "terzo mercoledì": [idx(ennesimo(m, 2, 3)) for m in mesi], "riunione FED": [idx(d) for d in ar.riunioni().query("banca=='FED'").data], "riunione BCE": [idx(d) for d in ar.riunioni().query("banca=='BCE'").data], "riunione BOE": [idx(d) for d in ar.riunioni().query("banca=='BOE'").data], "riunione BOJ": [idx(d) for d in ar.riunioni().query("banca=='BOJ'").data]}
R = []
for n, u in date.items():
    u = np.array(sorted({int(x) for x in u if 2 < x < len(CAL) - 2})); N, X = [], []
    for g in ("prima", "dopo"): a, b, _ = casi(u, F, S, g); N += a; X.append(b)
    X = np.hstack(X); pari = np.arange(len(u)) % 2 == 0; sett = CAL[u].year <= 2018
    for nome, a in (("anni", sett), ("mesi alterni", pari)): t1, t2 = t(X[a]), t(X[~a]); top = np.argsort(-np.abs(t1))[:50]; top2 = np.argsort(-np.abs(t2))[:50]; R.append({"data": n, "metà": nome, "legame dei t": np.corrcoef(np.nan_to_num(t1), np.nan_to_num(t2))[0, 1], "le 50 migliori, t nell'altra metà": np.mean([(np.sign(t1[top]) * t2[top]).mean(), (np.sign(t2[top2]) * t1[top2]).mean()])})
d = pd.DataFrame(R); print(d.pivot(index="data", columns="metà").round(2).to_string())
