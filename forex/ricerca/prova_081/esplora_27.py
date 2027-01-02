"""Prova 081, ventisettesimo giro: i dati economici insegnati dal 2007 (calendario e cambi ufficiali, solo passato, riallenato ogni anno): che peso prende ogni indice di sorprese
fra valute, e che cosa rende nel 2016-2020 un modello che usa quei pesi, da solo e con le misure di ritorno."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, CAL, riga, tabella, quote
S7 = ["EUR", "GBP", "JPY", "CHF", "AUD", "NZD", "CAD"]; d = ar.cambi_bce(); X = pd.DataFrame({v: np.log(d["USD"]) - (np.log(d[v]) if v != "EUR" else 0) for v in G10}); X = X[X.index.dayofweek < 5]; X = X.reindex(pd.bdate_range("1999-01-04", ar.FINE)).ffill(limit=5)
TIPI = {"fiducia": r"PMI|ISM|Confidence|Sentiment|ZEW|Ifo", "lavoro": r"Employment|Unemployment|Claim|Payroll|Wage|Earnings", "prezzi": r"CPI|PPI|Price|Inflation", "crescita": r"GDP|Retail|Production|Orders|Trade Balance|Spending", "tutti": "."}
s = sg.sorprese(); s = s[s.valuta.isin(S7) & s.sorpresa.notna()]
def indice(rx, vita, forza=1):
    q = s[s.nome.str.contains(rx, case=False, regex=True) & (s.forza >= forza)]; t = (q.sorpresa * q.forza).groupby([q.giorno, q.valuta]).sum().unstack().reindex(columns=S7).reindex(pd.date_range("2007-01-01", ar.FINE)).fillna(0.0).ewm(halflife=vita * 1.4).mean().shift(1).reindex(X.index); return t.sub(t.mean(axis=1), axis=0).div(t.std(axis=1), axis=0).clip(-2.5, 2.5)
v = X[S7].diff().ewm(halflife=60, min_periods=60).std(); R = []; W = []
def rel(x): return x.sub(x.mean(axis=1), axis=0)
rit = {f"rit{k}": rel((X[S7] - X[S7].rolling(k).mean()) / v / np.sqrt(k)).clip(-4, 4) for k in (60, 130, 768)}
def modello(F, av, lam=.02):
    y = rel((X[S7].shift(-av) - X[S7]) / v / np.sqrt(av)).clip(-4, 4); out = pd.DataFrame(0.0, index=X.index, columns=S7); co = {}
    for a in range(2016, ar.FINE.year + 1):
        i = X.index[(X.index >= "2008-01-01") & (X.index < pd.Timestamp(f"{a}-01-01") - pd.Timedelta(days=int(av * 1.5) + 3))]; A = np.column_stack([f.loc[i].to_numpy().ravel() for f in F.values()]); b = y.loc[i].to_numpy().ravel(); m = np.isfinite(A).all(1) & np.isfinite(b); w = np.linalg.solve(A[m].T @ A[m] + lam * m.sum() * np.eye(A.shape[1]), A[m].T @ b[m]); co[a] = w.round(3); g = out.index.year == a; out[g] = sum(w[n] * f[g].fillna(0.0) for n, f in enumerate(F.values()))
    return out.shift(1), co
for vita in (21, 63, 126):
    for n, rx in TIPI.items():
        o, co = modello({n: indice(rx, vita)}, 10); r = riga(f"{n} {vita}", quote(o.reindex(sg.GG), lisciato=5)); r["peso"] = [float(x[0]) for x in co.values()]; R.append(r)
for vita in (63,):
    F = {n: indice(rx, vita) for n, rx in TIPI.items() if n != "tutti"}; o, co = modello(F, 10); r = riga(f"quattro tipi {vita}", quote(o.reindex(sg.GG), lisciato=5)); R.append(r); print(pd.DataFrame(co, index=list(F)).to_string())
    o, co = modello({"fiducia": F["fiducia"], **rit}, 10); R.append(riga("fiducia e ritorno", quote(o.reindex(sg.GG), lisciato=5))); print(pd.DataFrame(co, index=["fiducia", *rit]).to_string()); o, co = modello(rit, 10); R.append(riga("solo ritorno", quote(o.reindex(sg.GG), lisciato=5))); print(pd.DataFrame(co, index=list(rit)).to_string())
print(pd.DataFrame(R).set_index("nome").round(2)[["lordo", "netto", "2016", "2017", "2018", "2019", "2020", "peso"]].to_string())
