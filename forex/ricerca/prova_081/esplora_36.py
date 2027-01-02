"""Prova 081, trentaseiesimo giro: a fine mese, oltre alla borsa contano i titoli, l'oro, il petrolio, il dollaro, la volatilità, la grandezza del mese, il trimestre, i mesi dell'anno?"""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc, segnali as sg, lab
from forex.ricerca.prova_081.lab import G10, EM
CAL = rc.CAL; m, n = (x.to_numpy() for x in rc.posti()); lav = ~rc.feste_di_londra(CAL); u = np.where((m == 0) & lav)[0]; u = u[u > 22]; u = u[u < len(CAL) - 7]; p = rc.prezzi("L").reindex(CAL); pa = lab.prezzi("L").reindex(CAL)
pr = np.r_[np.where((m == 0) & lav)[0]]; prec = np.array([pr[np.searchsorted(pr, j) - 1] for j in u]); mt = lambda s, k: (s.iloc[u + k].to_numpy() - s.iloc[prec].to_numpy())
S = {"borsa": sg.borse()["USD"].reindex(CAL).ffill(), "titoli USA (rendimento)": sg.due_anni()["USD"].reindex(CAL).ffill(), "titoli euro": sg.due_anni()["EUR"].reindex(CAL).ffill(), "oro": sg.materie("XAUUSD").reindex(CAL).ffill(), "petrolio": sg.materie("BCOUSD").reindex(CAL).ffill(), "dollaro": -p[G10].mean(axis=1), "borsa euro": sg.borse()["EUR"].reindex(CAL).ffill(), "borsa giappone": sg.borse()["JPY"].reindex(CAL).ffill()}
GR = {"europa": rc.EUROPA, "merci": ["AUD", "NZD", "CAD"], "yen": ["JPY"], "est": ["PLN", "HUF", "CZK"]}; z = lambda x: np.clip((x - 0) / x.std(), -2, 2)
for g, c in GR.items():
    v = pa[c].mean(axis=1); gam = {"prima": ((v.iloc[u].to_numpy() - v.iloc[u - 2].to_numpy()) * 1e4, -2), "dopo": ((v.iloc[u + 5].to_numpy() - v.iloc[u].to_numpy()) * 1e4, 0)}
    for nome, (y, k) in gam.items():
        b = z(mt(S["borsa"], k)); out = []
        for q, s in S.items():
            if q == "borsa": A = np.column_stack([np.ones(len(u)), b])
            else: A = np.column_stack([np.ones(len(u)), b, z(np.nan_to_num(mt(s, k)))])
            co, *_ = np.linalg.lstsq(A, y, rcond=None); e = y - A @ co; se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * (e @ e) / (len(y) - A.shape[1])); out.append(f"{q} {co[-1]:.0f} ({co[-1] / se[-1]:.1f})")
        print(g, nome, "|", "; ".join(out))
e = pa[rc.EUROPA].mean(axis=1); b = np.sign(mt(S["borsa"], -2)); l1 = (e.iloc[u].to_numpy() - e.iloc[u - 2].to_numpy()) * 1e4 * b; b0 = np.sign(mt(S["borsa"], 0)); l2 = -(e.iloc[u + 5].to_numpy() - e.iloc[u].to_numpy()) * 1e4 * b0; mesi = CAL[u].month
t = lambda x: (len(x), round(x.mean(), 1), round(x.mean() / x.std(ddof=1) * len(x) ** .5, 1)); big = np.abs(mt(S["borsa"], 0)) > np.median(np.abs(mt(S["borsa"], 0)))
for nome, k in (("tutti", np.ones(len(u), bool)), ("borsa su", b0 > 0), ("borsa giù", b0 < 0), ("mese grande", big), ("mese piccolo", ~big), ("trimestre", mesi % 3 == 0), ("altri", mesi % 3 != 0), ("2016-2018", CAL[u].year <= 2018), ("2019-2020", CAL[u].year > 2018)): print(f"{nome:14s} prima {t(l1[k])} dopo {t(l2[k])}")
print("legame fra le due gambe dello stesso mese", round(np.corrcoef(l1, l2)[0, 1], 2), "| vinte prima %", round((l1 > 0).mean() * 100), "dopo %", round((l2 > 0).mean() * 100), "| prima senza le 5 migliori", t(np.sort(l1)[:-5]), "dopo", t(np.sort(l2)[:-5]))
