"""Prova 081, dodicesimo giro: la stessa ricerca di finestre intorno ad altre date fisse: terzo venerdì, metà mese, primo venerdì, terzo mercoledì dei trimestri, riunioni americane."""
import numpy as np, pandas as pd, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import sys; sys.argv = ["x", "1"]
    from forex.ricerca.prova_081.esplora_9 import scansione, S, F, CAL, ult
from forex.ricerca import anni_di_ricerca as ar
mesi = pd.period_range("2016-01", CAL[-1].to_period("M"), freq="M"); idx = lambda d: int(CAL.searchsorted(pd.Timestamp(d)))
def ennesimo(m, g, n):
    d = pd.date_range(m.start_time, m.end_time.normalize()); d = d[d.dayofweek == g]; return d[n - 1]
date = {"terzo venerdi": [idx(ennesimo(m, 4, 3)) for m in mesi], "primo venerdi": [idx(ennesimo(m, 4, 1)) for m in mesi], "metà mese 15": [idx(m.start_time + pd.Timedelta(days=14)) for m in mesi],
        "giorno 20": [idx(m.start_time + pd.Timedelta(days=19)) for m in mesi], "giorno 25": [idx(m.start_time + pd.Timedelta(days=24)) for m in mesi], "riunione FED": [idx(d) for d in ar.riunioni().query("banca=='FED'").data], "riunione BCE": [idx(d) for d in ar.riunioni().query("banca=='BCE'").data]}
for n, u in date.items():
    u = np.array(sorted(x for x in u if x < len(CAL) - 1)); d = scansione(u, F, S, minimo=30); d = d[~((d.k < -5) & ("riunione" in n))]; print(n, len(d), "massimo", round(d.t.abs().max(), 2), "sopra 3:", (d.t.abs() > 3).sum())
    print(d.reindex(d.t.abs().sort_values(ascending=False).index).head(7).round(2).to_string(header=False))
