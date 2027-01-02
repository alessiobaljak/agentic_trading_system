"""Prova 081, venticinquesimo giro: un modello che impara dai cambi ufficiali dal 1999 (solo passato, riallenato ogni anno) quanto il dollaro continua o torna indietro
secondo il posto nel mese; si guarda solo che cosa rende nel 2016-2020."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import lab
from forex.ricerca.prova_081.lab import G10, CAL, prezzi, riga, tabella
d = ar.cambi_bce(); X = pd.DataFrame({v: np.log(d["USD"]) - (np.log(d[v]) if v != "EUR" else 0) for v in G10}).dropna(); X = X[X.index.dayofweek < 5]
def posto(i):
    g = pd.bdate_range(i[0], i[-1] + pd.Timedelta(days=40)); g = g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]; m = pd.Series(g.to_period("M"), index=g); return m.groupby(m).cumcount(ascending=False).reindex(i), (m.groupby(m).cumcount() + 1).reindex(i)
def tabellone(P, grp):
    """Una riga per giorno: posto nel mese, movimento del dollaro del mese prima (da fine mese a fine mese) e del mese in corso, rendimento del giorno dopo del gruppo."""
    manca, n = posto(P.index); mesi = P.index.to_period("M"); dol = -P[G10].mean(axis=1); u = dol.groupby(mesi).last(); h = lambda k: u.reindex(mesi - k).to_numpy(); v = dol.diff().ewm(halflife=60, min_periods=60).std().to_numpy() * np.sqrt(21)
    g = P[grp].mean(axis=1); return pd.DataFrame({"manca": manca, "n": n, "scorso": (h(1) - h(2)) / v, "corso": (dol.to_numpy() - h(1)) / v, "y": (g.shift(-1) - g) / (v / np.sqrt(21))}, index=P.index)
E3 = ["EUR", "GBP", "CHF"]; R = []; T = tabellone(X, E3); Q = tabellone(prezzi(11)[G10].dropna(), E3).reindex(CAL)
fasce = {"n1-5": (T.n <= 5, Q.n <= 5), "n1-3": (T.n <= 3, Q.n <= 3), "n4-6": (T.n.between(4, 6), Q.n.between(4, 6)), "n6-10": (T.n.between(6, 10), Q.n.between(6, 10)), "n11-15": (T.n.between(11, 15), Q.n.between(11, 15)), "ultimi 2-5": (T.manca.between(1, 5) & (T.n > 10), Q.manca.between(1, 5) & (Q.n > 10)), "ultimo": (T.manca == 0, Q.manca == 0)}
for nome, (a, b) in fasce.items():
    for f in ("scorso", "corso"):
        w = pd.Series(0.0, index=CAL); co = []
        for y in range(2016, ar.FINE.year + 1):
            t = T[a & (T.index < f"{y}-01-01")].dropna(); x = t[f].clip(-2, 2); k = float((x * t.y.clip(-4, 4)).sum() / ((x ** 2).sum() + 50)); co.append(round(k, 3)); m = b.fillna(False).to_numpy() & (CAL.year == y); w[m] = (np.sign(k) * Q[f].clip(-1, 1)).fillna(0.0)[m]
        r = riga(f"{nome} {f}", pd.DataFrame({v: w / 3 for v in E3})); r["pesi imparati"] = co; R.append(r)
print(pd.DataFrame(R).set_index("nome").round(2)[["lordo", "netto", "2016", "2017", "2018", "2019", "2020", "pesi imparati"]].to_string())
