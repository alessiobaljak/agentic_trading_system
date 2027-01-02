"""Prova 053, passo 4: perdita peggiore dentro il giorno, minuto per minuto (chiusure dei minuti), una coppia alla volta."""
import numpy as np
import pandas as pd
from motore import RADICE, TUTTE, CAL, GRUPPI, VERSIONI, TMP, FX
from prepara import ora_ny
from forex.ricerca import dati

QUI = RADICE / "forex/ricerca/prova_053"
tr = pd.read_pickle(TMP / "tracce.pkl")
T, N = len(CAL), 1440                          # minuto 0 = 17:00 di New York del giorno prima
somma = {k: np.zeros((T, N)) for k in tr}
for c in TUTTE:
    m = dati.minuti(c, range(2016, 2025))
    ny = ora_ny(m.index) + pd.Timedelta(hours=7)
    i = CAL.get_indexer(ny.normalize())
    s = (ny.hour * 60 + ny.minute).to_numpy()
    P = np.full((T, N), np.nan)
    ok = i >= 0
    P[i[ok], s[ok]] = m["c"].to_numpy()[ok]
    idx = np.where(~np.isnan(P), np.arange(N), -1)
    np.maximum.accumulate(idx, axis=1, out=idx)
    P = np.where(idx >= 0, P[np.arange(T)[:, None], np.maximum(idx, 0)], np.nan)
    fx = FX[c[3:]]
    for (gr, v), x in tr.items():
        if c not in GRUPPI[gr]:
            continue
        j = GRUPPI[gr].index(c); a = x["tracce"]
        mark = a["mark"][:, j][:, None]
        Q = np.where(np.isnan(P), mark, P)
        pnl = a["u0"][:, j][:, None] * (Q - mark) * fx[:, None]
        for t, k, istante, prezzo, costo in a["ex"]:
            if k != j:
                continue
            n = ora_ny(pd.DatetimeIndex([istante]))[0] + pd.Timedelta(hours=7)
            da = n.hour * 60 + n.minute
            pnl[t, da:] = (a["u0"][t, j] * (prezzo - mark[t, 0]) + a["u1"][t, j] * (Q[t, da:] - prezzo)) * fx[t] - costo
        somma[gr, v] += pnl
    del P, m
righe = []
for (gr, v), x in tr.items():
    E0, serie = x["tracce"]["E0"], x["serie"].to_numpy()
    dentro = np.minimum(somma[gr, v].min(axis=1) / E0, serie)
    prima = np.concatenate(([1.0], np.cumprod(1 + serie)[:-1]))
    picco = np.maximum(1, np.maximum.accumulate(np.concatenate(([1.0], np.cumprod(1 + serie))))[:-1])
    t = int(np.argmin(dentro))
    righe.append({"gruppo": gr, "versione": v, "perdita_peggiore_dentro_il_giorno": float(dentro[t]), "giorno": str(CAL[t].date()),
                  "perdita_peggiore_a_fine_giorno": float(serie.min()), "giorno_fine": str(CAL[int(np.argmin(serie))].date()),
                  "discesa_max_dentro_il_giorno": float((prima * (1 + dentro) / picco - 1).min())})
d = pd.DataFrame(righe)
d.to_csv(QUI / "dentro_il_giorno.csv", index=False, float_format="%.6g")
print(d.to_string(index=False))
