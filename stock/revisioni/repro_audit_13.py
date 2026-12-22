# Audit della 13: rifatta da zero (senza P13.serie_notte) e con i valori estremi tagliati, per vedere se il guadagno viene da errori nei prezzi
import numpy as np, pandas as pd
from stock.paper import aggiorna as A
from stock.ricerca.prova_013 import prova as P13
P, spy, u = A.P6.carica()
notte, elig, scambi = A.P6.prepara(P, u)
N, E, D = notte.to_numpy(float), elig.to_numpy(bool), scambi.to_numpy(float)
sg = notte.rolling(252, min_periods=227).mean().to_numpy()
rif = pd.read_csv(P13.RIS / "serie_1.csv", index_col=0, parse_dates=True)
T = P13.tassi_da_costi()["1 C_posizioni"]
def rifai(taglio=None, salta_ieri=False):
    out = {}; estremi = 0; contr = 0.0; tot = {}
    for t in range(252, len(notte) - 1):
        ok = E[t] & ~np.isnan(sg[t])
        k = np.flatnonzero(ok)
        if len(k) < 100: continue
        o = k[np.argsort(sg[t][k], kind="stable")]; L, S = o[-50:], o[:50]
        r = N[t + 1]; a, b = np.nan_to_num(r[L]), np.nan_to_num(r[S])
        e = (np.abs(a) > .3).sum() + (np.abs(b) > .3).sum(); estremi += e
        if e: contr += .01 * (a[np.abs(a) > .3].sum() - b[np.abs(b) > .3].sum())
        if taglio: a, b = np.clip(a, -taglio, taglio), np.clip(b, -taglio, taglio)
        out[notte.index[t + 1]] = .01 * (a.sum() - b.sum())
        for j, v in zip(np.r_[L, S], np.r_[a, -b]): tot[j] = tot.get(j, 0) + .01 * v
    return pd.Series(out), estremi, contr, pd.Series({notte.columns[j]: v for j, v in tot.items()}).sort_values()
x, e, c, tot = rifai(); com = x.index.intersection(rif.index)
an = lambda z: ((1 + z).prod() ** (252 / len(z)) - 1) * 100
print("giorni comuni", len(com), "su", len(rif), "| lordo da zero %.2f%% salvato %.2f%% corr %.5f" % (an(x[com]), an(rif.lordo[com]), np.corrcoef(x[com], rif.lordo[com])[0, 1]), "| netto salvato %.2f%%" % an(rif.netto[com]))
print("posizioni con notte oltre 30%:", e, "contributo totale in punti %.2f su %.2f" % (c * 100, x.sum() * 100))
for t in (.3, .15, .08): print("notti tagliate a ±%d%%: lordo %.2f%%" % (t * 100, an(rifai(t)[0][com])))
print("titoli che danno di più:", tot.tail(6).mul(100).round(2).to_dict(), "| di meno:", tot.head(4).mul(100).round(2).to_dict(), "| senza i 10 migliori: %.1f punti su %.1f" % (tot.iloc[:-10].sum() * 100, tot.sum() * 100))
