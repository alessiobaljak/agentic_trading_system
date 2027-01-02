"""Prova 72: conteggi di contorno: mesi con posizione, ritardi delle uscite, segnali del 14-15 gennaio 2015."""
import pandas as pd
from segnale import LISTE, QUI, VERSIONI, londra16, segnale, pagamenti, GIORNI

for n, (p, tenuta) in VERSIONI.items():
    x = pd.read_csv(QUI / f"serie_{n}.csv", index_col=0, parse_dates=True).netto
    g = x.groupby([x.index.year, x.index.month])
    m = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
    attivi = g.apply(lambda v: (v != 0).any())
    t = pd.read_csv(QUI / f"operazioni_{n}.csv.gz", parse_dates=["entrata", "uscita"])
    pm = m[m.index.get_level_values(1).isin([3, 4, 5])]
    print(n, "mesi", len(m), "con posizione", int(attivi.sum()), "in guadagno", int((m > 0).sum()), "su quelli con posizione %", round((m[attivi] > 0).mean() * 100, 1),
          "| netto marzo-maggio %", round(x[x.index.month.isin([3, 4, 5])].sum() * 100, 2), "altri mesi %", round(x[~x.index.month.isin([3, 4, 5])].sum() * 100, 2))
    s = t[t.uscita_slittata]
    print("  uscite slittate", len(s), "netto sul conto % di quelle", round(s.netto_sul_conto.sum() * 100, 2), "anni", s.entrata.dt.year.tolist())
for v in LISTE:
    x = pagamenti(v)
    x = x[x.motivo == ""]
    D = (x.resa * x.taglia).groupby(x.paga).sum().reindex(GIORNI, fill_value=0.0)
    S = D + D.shift(1).fillna(0)
    q = S.rolling(252, min_periods=200).quantile(0.95)
    print(v, "segnale 14 e 15 gennaio 2015:", [bool(S[d] > 0 and S[d] >= q[d]) for d in pd.to_datetime(["2015-01-14", "2015-01-15"])])
