"""Prova 081, ventottesimo giro: il dollaro intorno alle riunioni americane ora per ora e valuta per valuta; fine mese con la borsa di casa accanto a quella americana."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import lab, segnali as sg, ricette as rc
from forex.ricerca.prova_081.lab import G10, EM, VAL, CAL, prezzi, riga, tabella
def t(x): x = np.asarray(x, float); x = x[np.isfinite(x)]; return x.mean() / x.std(ddof=1) * np.sqrt(len(x)) if len(x) > 5 else 0
OR = [3, 7, 9, 11, 13, 15, 16]; P = {h: prezzi(h).reindex(CAL) for h in OR}; U = {h: -P[h][G10].mean(axis=1).to_numpy() * 1e4 for h in OR}
for banca in ("FED", "BCE", "BOE"):
    ev = [CAL.get_loc(pd.Timestamp(d)) for d in ar.riunioni().query("banca==@banca").data if pd.Timestamp(d) in CAL]; ev = [i for i in ev if 4 < i < len(CAL) - 6]; an = np.array([CAL[i].year for i in ev]); R = []
    for a, h, b, h2 in [(-3, 11, -1, 11), (-2, 11, -1, 11), (-1, 11, 0, 11), (-1, 15, 0, 13), (-1, 11, 0, 13), (-1, 16, 0, 16), (0, 3, 0, 13), (-1, 11, 0, 15), (-1, 11, 1, 11), (0, 11, 1, 11), (0, 15, 1, 11), (1, 11, 2, 11), (1, 11, 4, 11), (1, 11, 6, 11)]:
        x = np.array([U[h2][i + b] - U[h][i + a] for i in ev]); R.append({"da": f"{a} {h}", "a": f"{b} {h2}", "n": len(x), "dollaro bp": x.mean(), "t": t(x), **{y: x[an == y].mean() for y in range(2016, 2021)}})
    print(banca); print(pd.DataFrame(R).round(1).to_string(index=False))
ev = [CAL.get_loc(pd.Timestamp(d)) for d in ar.riunioni().query("banca=='FED'").data if pd.Timestamp(d) in CAL]; R = []
for n, g in (("nove", G10), ("europa", rc.EUROPA), ("merci", ["AUD", "NZD", "CAD"]), ("yen", ["JPY"]), ("emergenti", ["MXN", "ZAR"]), ("yen ed euro", ["JPY", "EUR"])):
    for a, L in ((-1, 1), (-1, 2), (-2, 2), (-2, 3)):
        w = pd.DataFrame(0.0, index=CAL, columns=g)
        for i in ev: w.iloc[i + a:i + a + L] = 1 / len(g)
        R.append(riga(f"prima FED {a} per {L} {n}", w))
print(tabella(R))
# borsa di casa a fine mese
manca, n = rc.posti(); k = manca.to_numpy(); u = np.where(k == 0)[0]; u = u[u > 25]; b = np.log(ar.indici()); fine = b.groupby(b.index.to_period("M")).last(); ult = b.reindex(b.index.union(CAL - pd.Timedelta(days=1))).ffill().reindex(CAL - pd.Timedelta(days=1)).set_axis(CAL); R = []
for v in [x for x in VAL if x in b and x != "EUR"] + ["EUR"]:
    for nome, da, a in (("prima", -2, 0), ("dopo", 0, 6)):
        y = np.array([(P[11][v].iloc[min(j + a, len(CAL) - 1)] - P[11][v].iloc[j + da]) * 1e4 for j in u]); i = [j + min(da, 0) for j in u]; m = CAL[i].to_period("M"); xu, xl = (ult[c].iloc[i].to_numpy() - fine[c].reindex(m - 1).to_numpy() for c in ("USD", v)); ok = np.isfinite(xl) & np.isfinite(y); A = np.column_stack([np.ones(ok.sum()), np.clip(xu[ok] / .02, -2, 2), np.clip(xl[ok] / .02, -2, 2)]); co, res, _, _ = np.linalg.lstsq(A, y[ok], rcond=None); s2 = ((y[ok] - A @ co) ** 2).sum() / (ok.sum() - 3); se = np.sqrt(np.diag(s2 * np.linalg.inv(A.T @ A))); R.append({"valuta": v, "gamba": nome, "costante t": co[0] / se[0], "USA bp": co[1], "USA t": co[1] / se[1], "casa bp": co[2], "casa t": co[2] / se[2]})
print(pd.DataFrame(R).round(1).pivot(index="valuta", columns="gamba").to_string())
