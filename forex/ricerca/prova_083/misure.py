"""Prova 83: tutte le misure delle ricette congelate, scritte in misure.csv, per_coppia.csv e a schermo in breve."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats
from forex.ricerca import anni_di_ricerca as ar, esame
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import dati
R = {N: rc.conto(C, dati(C["ora"], C["coppie"]), dettaglio=True) for N, C in rc.RICETTE.items()}; sh = [esame.sharpe(r[0]) for r in R.values()]; righe, cop = {}, []
def prob(v, versioni):
    n = esame.giorni_efficaci(v); r = esame.sharpe(v) / np.sqrt(260); r0 = esame.soglia_versioni(versioni, len(v)) / np.sqrt(260); den = np.sqrt(max(1e-12, 1 - stats.skew(v) * r + (stats.kurtosis(v) + 2) / 4 * r * r)); return esame.sharpe(v) * np.sqrt(n / 260), float(stats.norm.cdf((r - r0) * np.sqrt(n - 1) / den)), n
def discesa(s): k = np.cumprod(1 + s.to_numpy()); return (k / np.maximum(1, np.maximum.accumulate(k)) - 1).min()
MIN = {}
for N, (s, ops, tot, perc, lev, unita) in R.items():
    C = rc.RICETTE[N]; v = s.to_numpy(); t, p, n = prob(v, sh); o = ops.copy(); lordo, costo, inte = o.usd / o.conto, o.spese / o.conto, o.interessi / o.conto; a = ((1 + s).groupby(s.index.year).prod() - 1) * 100
    d2 = rc.conto(C, dati(C["ora"], C["coppie"]), differenza=2.0); a2 = ((1 + d2).groupby(d2.index.year).prod() - 1) * 100; pc = perc.sum(); val = o.peso.abs()
    peggio = []                                          # perdita peggiore dentro il giorno, minuto per minuto, contro la chiusura della sera prima
    for y in ar.ANNI:
        g = s.index[s.index.year == y]; L = []
        for q in C["coppie"]:
            m = ar.minuti(q, [y]); ny = m.index.tz_localize("UTC").tz_convert(rc.NY).tz_localize(None); k = (ny + pd.Timedelta(hours=7)).normalize(); c0 = dati(9, [q])[q].c.reindex(s.index).ffill().shift(1); u1 = unita[q]; u0 = unita[q].shift(1).fillna(0); dopo = (ny.hour >= 9) & (ny.hour < 17); u = np.where(dopo, u1.reindex(k).to_numpy(), u0.reindex(k).to_numpy()); L.append(pd.Series(u * (1 - c0.reindex(k).to_numpy() / m.c.to_numpy()), m.index).rename(q))
        X = pd.concat(L, axis=1); kk = (X.index.tz_localize("UTC").tz_convert(rc.NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize(); X = X.groupby(kk).ffill().fillna(0).sum(axis=1); peggio.append(X.groupby(kk).min())
    pg = pd.concat(peggio); tre = pd.Series(v, s.index); neg = pc[pc > 0]
    righe[N] = {"punti l'anno": ((1 + s).prod() ** (260 / len(s)) - 1) * 100, **{str(k): x for k, x in a.items()}, "discesa": discesa(s) * 100, "volatilita'": v.std() * np.sqrt(260) * 100, "Sharpe": esame.sharpe(v), "t robusto": t, "giorni efficaci": n, "probabilita' (tre ricette)": p, "mesi su 100": esame.mesi_in_guadagno(s), "operazioni": len(o), "ordini": int(o.ordini.sum() + o.fuori.notna().sum()),
                "medio per operazione prima delle spese, % del conto": lordo.mean() * 100, "dopo le spese, % del conto": (lordo + costo + inte).mean() * 100, "medio prima, punti base del valore aperto": lordo.sum() / val.sum() * 1e4, "medio dopo, punti base del valore aperto": (lordo + costo + inte).sum() / val.sum() * 1e4, "operazioni in guadagno su 100": ((lordo + costo + inte) > 0).mean() * 100,
                "prezzo, punti l'anno": tot.prezzo.mean() * 26000, "differenza e scarto": tot.spese.mean() * 26000, "interessi incassati": tot.incassati.mean() * 26000, "interessi pagati": tot.pagati.mean() * 26000, "leva media": lev.mean(), "leva massima": lev.max(), "giorni con posizione su 100": (lev > 0).mean() * 100,
                "differenza doppia: punti l'anno": ((1 + d2).prod() ** (260 / len(d2)) - 1) * 100, "differenza doppia: anno peggiore": a2.min(), "peggiore dentro il giorno": pg.min() * 100, "giorno del peggiore": pg.idxmin().strftime("%d/%m/%Y"), "giorno peggiore alle 17": s.min() * 100, "data": s.idxmin().strftime("%d/%m/%Y"), "7 ottobre 2016": tre["2016-10-07"] * 100, "3 gennaio 2019": tre["2019-01-03"] * 100, "quota della valuta migliore": pc.max() / pc.sum() * 100, "qual e'": pc.idxmax()[3:],
                "dieci giorni migliori su guadagno totale": np.sort(v)[-10:].sum() / v.sum() * 100, "2016-2018 Sharpe": esame.sharpe(s[:"2018"]), "2019-2020 Sharpe": esame.sharpe(s["2019":]), "senza marzo-aprile 2020: Sharpe": esame.sharpe(s[~((s.index >= "2020-03-01") & (s.index < "2020-05-01"))])}
    cop.append(pd.DataFrame({"ricetta": N, "coppia": perc.columns, "punti l'anno": perc.mean().to_numpy() * 26000, "Sharpe da sola": [esame.sharpe(perc[c]) for c in perc], "operazioni": [int((o.coppia == c).sum()) for c in perc], **{str(y): perc[perc.index.year == y].sum().to_numpy() * 100 for y in ar.ANNI}}))
m = pd.DataFrame(righe); m.to_csv(rc.QUI / "misure.csv"); pd.concat(cop).round(2).to_csv(rc.QUI / "per_coppia.csv", index=False); print(m.map(lambda x: round(x, 2) if isinstance(x, (float, np.floating)) else x).to_string()); print(pd.concat(cop).round(1).to_string(index=False))
# da dove viene il guadagno della ricetta 3 (somma semplice dei giorni): un motivo per volta, con la stessa grandezza che ha nella ricetta
Z = dict(fed=0.0, fuori=0.0, sorprese=0.0, fondi=0.0, coperture=0.0, ritorno=0.0); R3 = rc.RICETTE[3]
V = {"A, sette giorni dopo la Fed": dict(fed=2.0), "A, quota opposta nel resto del tempo": dict(fed=.54, fuori=1.0, dopo=(1, 1)), "B, sorprese di crescita": dict(sorprese=R3["sorprese"]), "C, gestori contro fondi": dict(fondi=R3["fondi"]), "D, coperture di fine mese": dict(coperture=R3["coperture"]), "E, ritorno dopo la fine del mese": dict(ritorno=R3["ritorno"])}; mot = {}
for k, q in V.items(): s = rc.conto({**R3, **Z, **q}, dati(9, R3["coppie"])); mot[k] = s; print(k, {int(a): round(float(b) * 100, 1) for a, b in s.groupby(s.index.year).sum().items()}, "punti l'anno", round(s.mean() * 26000, 1), "Sharpe", round(esame.sharpe(s), 2))
M = pd.DataFrame(mot); M.corr().round(2).to_csv(rc.QUI / "motivi_legami.csv"); print(M.corr().round(2).to_string())
