"""Prova 081, nono giro: ogni finestra del mese per ogni condizione (borsa, dollaro, titoli, petrolio, oro del mese) e gruppo di valute; e la stessa ricerca con le condizioni e le date mescolate."""
import sys
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, EM, VAL, CAL, prezzi
P = prezzi(11).reindex(CAL); GR = {"europa3": ["EUR", "GBP", "CHF"], "scandinave": ["SEK", "NOK"], "merci": ["AUD", "NZD", "CAD"], "yen": ["JPY"], "est": ["PLN", "HUF", "CZK"], "emergenti": ["MXN", "ZAR"]}
S = {k: P[v].mean(axis=1).to_numpy() * 1e4 for k, v in GR.items()}; S["merci-europa"] = S["merci"] - S["europa3"]; S["yen-europa"] = S["yen"] - S["europa3"]; S["est-euro"] = S["est"] - P["EUR"].to_numpy() * 1e4
B = sg.borse().reindex(CAL); D = sg.due_anni().reindex(CAL)
F = {"borsa": sg.materie("SPXUSD", 11).reindex(CAL).to_numpy(), "borsa EUR": B["EUR"].to_numpy(), "dollaro": -P[G10].mean(axis=1).to_numpy(), "titoli USA": D["USD"].ffill().to_numpy(), "oro": sg.materie("XAUUSD", 11).reindex(CAL).to_numpy(), "petrolio": sg.materie("BCOUSD", 11).reindex(CAL).to_numpy()}
mese = pd.Series(CAL.to_period("M"), index=CAL); a = mese.groupby(mese).cumcount(ascending=False).to_numpy(); ult = np.where(a == 0)[0][:-1]
def scansione(ult, F, S, minimo=45):
    R = []
    for k in range(-11, 9):
        for L in (1, 2, 3, 5):
            ok = (ult + k >= 1) & (ult + k + L < len(CAL)); j = ult[ok]; pr = np.r_[0, ult[:-1]][ok]
            q = np.minimum(j + k, j)                                           # la condizione guarda il mese fino a quel giorno, dopo la fine fino all'ultimo
            for g, s in S.items():
                r = s[j + k + L] - s[j + k]
                for n, f in {"sempre": None, **F}.items():
                    x = r if f is None else r * np.sign(f[q] - f[pr]); x = x[np.isfinite(x)]
                    if len(x) >= minimo: R.append((k, L, g, n, x.mean(), x.mean() / x.std(ddof=1) * np.sqrt(len(x))))
    return pd.DataFrame(R, columns=["k", "L", "gruppo", "cond", "media", "t"])
d = scansione(ult, F, S); print(len(d), "|t|>3:", (d.t.abs() > 3).sum()); print(d.reindex(d.t.abs().sort_values(ascending=False).index).head(40).round(2).to_string())
g = np.random.default_rng(81); M = []; n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
for _ in range(n):                                                             # date finte: la fine del mese spostata a caso di 4-17 giorni, diversa per mese, e prezzi veri
    u = ult - g.integers(5, 17, len(ult)); u = np.unique(u[u > 3]); q = scansione(u, F, S); M.append((q.t.abs().max(), (q.t.abs() > 3).sum(), q[q.cond == "borsa"].t.abs().max()))
M = pd.DataFrame(M, columns=["max", "quanti sopra 3", "max con borsa"]); print("date finte:"); print(M.describe(percentiles=[.5, .9, .95, .99]).round(2).to_string())
