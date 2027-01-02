"""Prova 081, quindicesimo giro: modello di un giorno (e tre) su tutte le misure brevi, una retta per valuta, riallenato ogni tre mesi col solo passato dal 2013; soglie di convinzione; ore diverse."""
import sys
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, EM, VAL, CAL, prezzi, riga, tabella, quote, sh, prova, a_rischio
def dati(ora, mercati=True):
    p = prezzi(ora); v = p.diff().ewm(halflife=40, min_periods=40).std(); r = p.diff() / v; usd = r[G10].mean(axis=1); f = {}
    for k in (1, 2, 3, 5): f[f"usd{k}"] = usd.rolling(k).mean() * np.sqrt(k); f[f"rischio{k}"] = (r[["AUD", "NZD", "MXN", "ZAR"]].mean(axis=1) - r[["JPY", "CHF"]].mean(axis=1)).rolling(k).mean() * np.sqrt(k)
    f["est1"] = r[["PLN", "HUF", "SGD"]].mean(axis=1)
    if mercati:
        for n in ("SPXUSD", "BCOUSD", "XAUUSD"):
            m = sg.materie(n, ora); d = m.diff(); d = d / d.ewm(halflife=40, min_periods=40).std()
            for k in (1, 3): f[f"{n}{k}"] = d.rolling(k).mean().reindex(p.index) * np.sqrt(k)
        for c in ("USD", "EUR"): d = sg.due_anni()[c].diff(); d = d / d.ewm(halflife=40, min_periods=40).std(); f[f"tassi{c}"] = d.rolling(3, min_periods=1).mean()
    return p, v, r, pd.DataFrame(f).clip(-4, 4)
def modello(ora=11, avanti=1, lam=200.0, mercati=True, passi=63, col=VAL, inizio="2016-01-01"):
    p, v, r, f = dati(ora, mercati); y = (p.shift(-avanti) - p) / v / np.sqrt(avanti); out = pd.DataFrame(0.0, index=p.index, columns=col); date = p.index[p.index >= inizio]
    for c in col:
        A = pd.concat([f, r[c].clip(-4, 4).rename("sua1"), (r[c].rolling(5).mean() * 5 ** .5).clip(-4, 4).rename("sua5")], axis=1); A0 = A.fillna(0.0).to_numpy(); b = y[c].clip(-4, 4).to_numpy(); ok = A["usd5"].notna().to_numpy() & np.isfinite(b)
        for s in range(0, len(date), passi):
            t0 = p.index.get_loc(date[s]); m = ok.copy(); m[max(t0 - avanti - 1, 0):] = False; w = np.linalg.solve(A0[m].T @ A0[m] + lam * np.eye(A0.shape[1]), A0[m].T @ b[m]); out.iloc[t0:t0 + passi, out.columns.get_loc(c)] = A0[t0:t0 + passi] @ w
    return out, v
if __name__ == "__main__":
    R = []
    for ora in (11, 15, 3):
        for avanti in (1, 3):
            for lam in (100., 1000.):
                for merc in (True, False):
                    o, v = modello(ora, avanti, lam, merc)
                    for cn, c in (("g10", G10), ("tutte", VAL)):
                        for soglia in (0.0, 0.1):
                            w = (o[c].where(o[c].abs() > soglia, 0.0) / v[c]).fillna(0.0); w = w.ewm(halflife=.5).mean() if avanti == 3 else w; R.append(riga(f"ora{ora} avanti{avanti} lam{lam:.0f} merc{int(merc)} {cn} s{soglia}", a_rischio(w, ora), ora))
    print(tabella(R))
