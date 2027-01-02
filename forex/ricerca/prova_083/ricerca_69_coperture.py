"""Ricerca 69: le coperture di fine mese: se la borsa americana ha corso piu' (o meno) di quelle estere nel mese, il dollaro si vende (o compra) negli ultimi giorni? 2014-12 - 2020."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.comune import lab, volat
L = lab(11); g = L.g; I = np.log(ar.indici().reindex(g, method="ffill")); v = volat(L); s = pd.Series(1, g); q = [g.year, g.month]; da = s.groupby(q).cumsum(); fi = da - s.groupby(q).transform("sum") - 1; est = ["EUR", "GBP", "SEK", "NOK", "AUD", "CAD", "JPY", "CHF"]; B = {"PANIERE": (-L.F[rc.PAESI] / v[rc.PAESI]).mean(axis=1) * 1.35, "EURUSD": L.F.EURUSD / v.EURUSD, "CE": (-L.F[["EURPLN", "EURHUF", "EURCZK"]] / v[["EURPLN", "EURHUF", "EURCZK"]]).mean(axis=1) * 1.4}; o = []
for dec in (-6, -5, -4, -3):
    for fine in (-1, 1, 3):
        for nome, x in {"usa-estero": I.USD - I[est].mean(axis=1), "usa": I.USD, "estero": I[est].mean(axis=1)}.items():
            r = []
            for i in np.flatnonzero((fi == dec).to_numpy()):
                k0 = i - int(da.iloc[i]); j = i + (-dec + fine if fine < 0 else -dec + fine - 1)
                if k0 < 0 or j >= len(g) or g[i] < pd.Timestamp("2014-12-15"): continue
                m = x.iloc[i - 1] - x.iloc[k0]; r.append((m, *[b.iloc[i:j].sum() for b in B.values()]))
            r = np.array(r); r = r[np.isfinite(r).all(1)]; z = np.clip(r[:, 0] / r[:, 0].std(), -2.5, 2.5); o.append((dec, fine, nome, len(r), *[round(np.mean(z * r[:, 1 + n]) / np.std(z * r[:, 1 + n]) * np.sqrt(len(r)), 1) for n in range(3)]))
d = pd.DataFrame(o, columns="decide esce segnale mesi PANIERE EURUSD CE".split()); print(d.to_string())
