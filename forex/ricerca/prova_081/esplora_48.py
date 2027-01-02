"""Prova 081, quarantottesimo giro: un modello coppia per coppia (non fra valute): ogni incrocio delle dieci valute guardato da solo, misure di prezzo con il segno, una retta comune a tutti,
solo passato, memoria che sfuma; e la direzione del solo dollaro con le misure lente più la borsa."""
import itertools
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import ricette as rc, lab, segnali as sg
from forex.ricerca.prova_081.lab import prova, sh
P = rc.prezzi().reindex(rc.GG).ffill(); P["USD"] = 0.0; VAL = list(P.columns); CO = list(itertools.combinations(VAL, 2)); L = pd.DataFrame({a + b: P[a] - P[b] for a, b in CO}); V = L.diff().ewm(halflife=30, min_periods=40).std() * 260 ** .5
F = [(L - L.shift(k)) / V / (k / 260) ** .5 for k in (1, 5, 10, 21, 42, 63, 126, 252)] + [(L - L.rolling(k).mean()) / V / (k / 260) ** .5 for k in (20, 60, 130, 260)] + [(L - (L.rolling(k).max() + L.rolling(k).min()) / 2) / V / (k / 260) ** .5 for k in (20, 60, 250)] + [L.diff().rolling(k).skew() for k in (60, 250)]
A = np.stack([f.clip(-4, 4).fillna(0.0).to_numpy() for f in F], axis=2); K = A.shape[2]; i0 = rc.GG.searchsorted(pd.Timestamp("2015-01-01"))
def mod(av, freno=1.0, meta=1.0, m=6):
    y = ((L.shift(-av) - L) / V / (av / 260) ** .5).clip(-4, 4).to_numpy(); out = np.zeros(L.shape)
    for t in pd.date_range("2016-01-01", ar.FINE, freq=f"{m}MS"):
        da, a = rc.GG.searchsorted(t), rc.GG.searchsorted(t + pd.DateOffset(months=m)); u = slice(i0, da - av - 1); pe = np.repeat(.5 ** ((t - rc.GG[u]).days.to_numpy() / 365 / meta), L.shape[1]); q, e = A[u].reshape(-1, K), y[u].ravel(); ok = np.isfinite(e); q, e, pe = q[ok], e[ok], pe[ok]; out[da:a] = A[da:a] @ np.linalg.solve((q * pe[:, None]).T @ q + freno * pe.sum() * np.eye(K), (q * pe[:, None]).T @ e)
    return pd.DataFrame(out, index=rc.GG, columns=L.columns)
def in_valute(o, lis=8):
    w = pd.DataFrame(0.0, index=rc.GG, columns=VAL)
    for a, b in CO: x = (o[a + b] / V[a + b]).fillna(0.0); w[a] += x; w[b] -= x
    w = w.drop(columns="USD").ewm(halflife=lis).mean(); return rc.al_rischio(w, P.drop(columns="USD"), .10)
R = []
def val(n, w): x, d = prova(w, "L", True); R.append({"nome": n, "lordo": sh(d.prezzo + d.interesse), "netto": sh(x), "dal 2017": sh(x["2017":]), **{str(a): x[str(a)].sum() * 100 for a in range(2016, 2021)}})
for av in (3, 5, 10, 21, 42):
    for me in (1.0, 3.0): val(f"coppie avanti {av} memoria {me}", in_valute(mod(av, meta=me)))
o = sum(mod(a) for a in (5, 10, 21)); val("coppie, tre orizzonti", in_valute(o)); nuovo = lambda s: s
# solo la parte sul dollaro o solo quella fra le altre valute
w = in_valute(o); dol = w.mean(axis=1); val("coppie, solo direzione del dollaro", rc.al_rischio(pd.DataFrame({c: dol for c in w}), P.drop(columns="USD"), .10)); val("coppie, senza dollaro", rc.al_rischio(w.sub(dol, axis=0), P.drop(columns="USD"), .10))
print(pd.DataFrame(R).set_index("nome").round(2).to_string())
