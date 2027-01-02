"""Prova 82: la perdita peggiore dentro il giorno, minuto per minuto, di una ricetta (conto prima delle spese, che qui pesano pochissimo).
  PYTHONPATH=. python3 -m forex.ricerca.prova_082.dentro_il_giorno N"""
import sys
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_082 import ricette as r

if __name__ == "__main__":
    n = int(sys.argv[1]); x, a = r.calcola(n); p, op = a["p"], a["operazioni"]; t = p["t"]; T = len(t); inizio = int(np.searchsorted(t, pd.Timestamp("2016-01-01")))
    riga = pd.Series(np.arange(T), index=t.strftime("%Y-%m-%d %H:%M")); v2 = r.dollari(p); conto = r.CONTO * (1 + x).cumprod().shift(1).fillna(1.0)
    base = conto.reindex(pd.DatetimeIndex(p["giorno"]), method="ffill").fillna(r.CONTO).to_numpy(); tot = np.zeros(T * 60)
    for j, c in enumerate(p["coppie"]):
        o = op[op["coppia"] == c]
        if o.empty: continue
        u = np.full(T, np.nan); u[riga[o["ora_greenwich"]].to_numpy()] = o["dopo"].to_numpy(); u = pd.Series(u).ffill().fillna(0).to_numpy(); prima = np.r_[0, u[:-1]]
        m = ar.minuti(c); i = pd.DatetimeIndex(m.index).as_unit("ns"); h = np.searchsorted(t, i.floor("h")); buono = (h < T) & (t[np.minimum(h, T - 1)] == i.floor("h")); k = (h * 60 + i.minute)[buono]; pr = m["c"].to_numpy()[buono]
        serie = np.full(T * 60, np.nan); serie[k] = pr; serie = pd.Series(serie).ffill().to_numpy(); d = np.diff(serie, prepend=serie[:1]); d = np.nan_to_num(d); mi = np.tile(np.arange(60), T); hh = np.repeat(np.arange(T), 60)
        unita = np.where(mi <= np.nan_to_num(p["xm"][:, j], nan=6)[hh], prima[hh], u[hh]); tot += unita * d * np.nan_to_num(v2[:, j])[hh] / base[hh]
    hh = np.repeat(np.arange(T), 60); g = pd.DatetimeIndex(p["giorno"])[hh]; s = pd.Series(tot, index=g)[inizio * 60:]; cum = s.groupby(level=0).cumsum(); peggio = cum.groupby(level=0).min() * 100
    print(f"ricetta {n}: peggiori giorni dall'interno, minuto per minuto", {str(k)[:10]: round(v, 1) for k, v in peggio.nsmallest(5).items()})
    print({g_: (round(float(peggio.get(pd.Timestamp(g_), np.nan)), 1), round(float(x.get(pd.Timestamp(g_), np.nan)) * 100, 1)) for g_ in ("2016-06-24", "2016-10-07", "2016-11-09", "2018-08-10", "2019-01-03", "2020-03-19")})
