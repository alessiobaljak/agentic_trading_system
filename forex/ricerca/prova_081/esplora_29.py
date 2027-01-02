"""Prova 081, ventinovesimo giro: scosse e moto breve insegnati dai cambi ufficiali dal 1999 (solo passato, riallenato ogni anno); si guarda che peso prendono e che cosa rendono nel 2016-2020."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, CAL, riga, tabella, prezzi
d = ar.cambi_bce(); X = pd.DataFrame({v: np.log(d["USD"]) - (np.log(d[v]) if v != "EUR" else 0) for v in G10}).dropna(); X = X[X.index.dayofweek < 5]; Q = prezzi(11)[G10].dropna()
def pezzi(P, L):
    r = P.diff(); s = r / r.rolling(60, min_periods=40).std().shift(1); dol = -r.mean(axis=1); sd = dol / dol.rolling(60, min_periods=40).std().shift(1); v = r.ewm(halflife=60, min_periods=60).std(); y = ((P.shift(-L) - P) / v / np.sqrt(L)).clip(-4, 4); yd = -((P.shift(-L) - P).mean(axis=1) / dol.ewm(halflife=60, min_periods=60).std() / np.sqrt(L)).clip(-4, 4); return s, sd, y, yd, v
R = []
for L in (1, 3, 5):
    s, sd, y, yd, v = pezzi(X, L); qs, qd, _, _, qv = pezzi(Q, L)
    for so, su in ((0, 1), (1, 2), (1.5, 9), (2, 9), (2.5, 9)):
        f = lambda z: np.sign(z).where((z.abs() > so) & (z.abs() <= su), 0.0)
        for nome, a, b, q in (("sé", f(s), y, f(qs)), ("dollaro", f(sd), yd, f(qd))):
            co, w = [], pd.DataFrame(0.0, index=Q.index, columns=G10)
            for an in range(2016, ar.FINE.year + 1):
                m = a.index < pd.Timestamp(f"{an}-01-01") - pd.Timedelta(days=2 * L + 3); A, B = a[m].to_numpy().ravel(), b[m].to_numpy().ravel(); ok = np.isfinite(A) & np.isfinite(B); k = (A[ok] * B[ok]).sum() / ((A[ok] ** 2).sum() + 200); co.append(round(float(k), 3)); g = q.index.year == an
                e = (q[g] * np.sign(k)) if nome == "sé" else pd.DataFrame({c: -q[g] * np.sign(k) for c in G10}); w[g] = e.to_numpy()
            w = (w.rolling(L, min_periods=1).sum().clip(-1, 1) * (.07 / (qv * 260 ** .5))).fillna(0.0) / 9; r = riga(f"{nome} {so}-{su} per {L}", w); r["peso"] = co; R.append(r)
print(pd.DataFrame(R).set_index("nome").round(2)[["lordo", "netto", "2016", "2017", "2018", "2019", "2020", "peso"]].to_string())
