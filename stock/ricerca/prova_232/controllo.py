"""Prova 232: rifa' a parte (senza conto.py) il segnale V1 e il conto lordo di alcuni giorni. Uso: python3 -m stock.ricerca.prova_232.controllo"""
import numpy as np, pandas as pd
from stock.ricerca.prova_232.dati import D

C, CR = (pd.read_parquet(D / f"barre_{k}.parquet").astype("float64") for k in ("C", "CR"))
U = pd.read_parquet(D / "universo.parquet"); A = pd.read_parquet(D / "aste.parquet").pivot(index="g", columns="col", values="a").reindex(index=C.index, columns=C.columns)
S = pd.read_csv(D.parents[1] / "prova_232" / "risultati" / "serie_V1.csv", index_col=0, parse_dates=True)
R = C / C.shift() - 1
for g in ("2017-01-03", "2018-06-20", "2020-03-16", "2022-11-25", "2024-12-31"):
    d = pd.Timestamp(g); i = C.index.get_loc(d); p = C.index[i - 1]
    x = R.loc[:d - pd.Timedelta(days=7), U[U.mese == g[:7]].col]; x = x[x.index.weekday == d.weekday()].tail(20)
    s = x.mean()[x.count() >= 16]; s = s[CR.loc[p, s.index].notna()].sort_values(ascending=False)
    tot = {}
    for lato, nomi, segno in (("l", s.index[:25], 1), ("c", s.index[-25:], -1)):
        v = pl = 0.0
        for c in nomi:
            n = int(160 // CR.at[p, c])
            a0 = A.at[p, c]; a0 = a0 if a0 == a0 and abs(a0 / CR.at[p, c] - 1) <= .2 else CR.at[p, c]
            dopo = next((t for t in C.index[i:] if CR.at[t, c] == CR.at[t, c]), None)
            r = 0.0
            if dopo is not None and n:
                a1 = A.at[dopo, c]; a1 = a1 if a1 == a1 and abs(a1 / CR.at[dopo, c] - 1) <= .2 else CR.at[dopo, c]
                r = a1 * (C.at[dopo, c] / CR.at[dopo, c]) / (a0 * (C.at[p, c] / CR.at[p, c])) - 1
            v += n * a0; pl += segno * n * a0 * r
        tot[lato] = (v / 1e4, pl / 1e4)
    y = S.loc[d]
    print(g, "lordo %.4f/%.4f contro %.4f/%.4f | lunghi %.6f contro %.6f | corti %.6f contro %.6f" % (tot["l"][0], tot["c"][0], y.lordo_lunghi, y.lordo_corti, tot["l"][1], y.pl_lunghi, tot["c"][1], y.pl_corti))
rel = (A / CR - 1).abs().stack()
print("asta contro barra: mediana %.5f, 99%% %.5f, oltre 2%% %.5f" % (rel.median(), rel.quantile(.99), (rel > .02).mean()))
