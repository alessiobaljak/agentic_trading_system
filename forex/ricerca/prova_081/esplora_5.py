"""Prova 081, quinto giro: calendario (giorno della settimana, posto nel mese), riequilibrio di fine mese, dati economici e riunioni delle banche centrali."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, VAL, CAL, prezzi
e = lab.mercato(11)["avanti"]; A = e.copy(); A["DOLLARO"] = -e[G10].mean(axis=1)
for v in G10: A[v + "_rel"] = e[v] - e[G10].mean(axis=1)
Y = A / A.rolling(120, min_periods=20).std().shift(1).bfill(); mezzo = Y.index < "2018-07-01"
def t(x): x = x.dropna(); return x.mean() / x.std() * np.sqrt(len(x)) if len(x) > 8 else 0
R = []
mese = pd.Series(CAL.to_period("M"), index=CAL); da = mese.groupby(mese).cumcount() + 1; a = mese.groupby(mese).cumcount(ascending=False)
gruppi = {f"giorno sett {g}": CAL.dayofweek == g for g in range(5)} | {f"inizio {k}": (da == k).to_numpy() for k in range(1, 11)} | {f"fine {k}": (a == k).to_numpy() for k in range(0, 10)}
for n, m in gruppi.items():
    for v in Y: R.append((n, v, t(Y[v][m]), t(Y[v][m & mezzo]), t(Y[v][m & ~mezzo])))
d = pd.DataFrame(R, columns=["quando", "valuta", "t", "t1", "t2"]); d["min"] = np.where(np.sign(d.t1) == np.sign(d.t2), np.minimum(d.t1.abs(), d.t2.abs()), 0)
print("casi", len(d), "|t|>3", (d.t.abs() > 3).sum(), "attesi", round(len(d) * .0027, 1)); print(d.sort_values("min", ascending=False).head(22).round(2).to_string())
# riequilibrio: borsa del mese fino a 2-4 giorni dalla fine contro la valuta negli ultimi giorni
b = sg.borse(); ini = b.groupby(b.index.to_period("M")).transform("first"); mt = (b - ini).reindex(CAL)
for k in (1, 2, 3, 4, 5):
    for tenuta in (1, 2, 3, 4):
        g = CAL[(a == k).to_numpy()]; f = (e[::-1].rolling(tenuta).sum()[::-1]).loc[g]; rel = mt.sub(mt["USD"], axis=0).loc[g]; c = [v for v in G10 if v in rel]
        x = -np.sign(rel[c]) * (f[c] / f[c].std()); m = x.mean(axis=1); u = np.sign(mt["USD"].loc[g]) * (f[G10] / f[G10].std()).mean(axis=1)
        print("fine mese", k, "tenuta", tenuta, "relativa", round(t(m), 2), round(t(m[:"2018-06"]), 2), round(t(m["2018-07":]), 2), "| vende dollari se borsa USA su", round(t(u), 2), round(t(u[:"2018-06"]), 2), round(t(u["2018-07":]), 2))
# sorprese: dopo un dato forte, valuta nei giorni dopo
s = sg.sorprese(); s = s[(s.forza == 3) & s.sorpresa.notna() & (s.giorno >= "2016-01-01")]; zz = s.groupby(["giorno", "valuta"]).sorpresa.sum().unstack().reindex(CAL)
for v in ["USD", "EUR", "GBP", "JPY", "AUD", "NZD", "CAD", "CHF"]:
    y = A["DOLLARO"] if v == "USD" else e[v]; y = y / y.rolling(120, min_periods=20).std().shift(1).bfill(); out = []
    for lag in (0, 1, 2, 3, 5):
        x = np.sign(zz[v]) * y.shift(-lag); x = x[zz[v].abs() > .5]; out.append(f"{t(x):.2f} ({t(x[:'2018-06']):.1f} {t(x['2018-07':]):.1f})")
    print("sorpresa", v, int((zz[v].abs() > .5).sum()), out)
