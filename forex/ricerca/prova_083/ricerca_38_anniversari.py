"""Ricerca 38: finestre dell'anno (giorno lavorativo contato da meta' dell'anno e dalla fine) scelte ogni anno solo col passato e provate l'anno dopo; quanto reggono fuori dal campione."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.lungo import *
DUE = {"ZARAUD": ("USDZAR", "AUDUSD", 1), "SEKNOK>EUR": ("EURSEK", "EURNOK", 1), "MXNCAD": ("USDMXN", "USDCAD", -1), "EM": ("USDZAR", "USDMXN", 1), "SC>USD": ("USDSEK", "USDNOK", 1), "CE>EUR": ("EURPLN", "EURHUF", 1)}
UNA = "USDSEK USDNOK USDPLN USDHUF USDCZK USDTRY USDZAR USDMXN USDSGD EURSEK EURNOK EURPLN EURHUF EURCZK".split(); COP = sorted(set(UNA) | {"AUDUSD", "USDCAD"}); Q = Lungo(COP, "1999-06-01"); g = Q.g
B = {p: pd.DataFrame({p: .10 / 16.12 / Q.v[p]}) for p in UNA}
for n, (a, b, s) in DUE.items(): w = .07 / 16.12 / Q.v[a]; B[n] = pd.DataFrame({a: w, b: s * (w if s < 0 or n == "ZARAUD" else .07 / 16.12 / Q.v[b])})
B["PANIERE"] = pd.DataFrame({p: .10 / 16.12 / Q.v[p] / 6 * 1.35 for p in "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD".split()}); nomi = list(B)
R1 = pd.DataFrame({n: (B[n].shift(1) * Q.R[list(B[n])]).sum(axis=1, min_count=len(B[n].columns)) for n in B}); R1 = R1 - R1.rolling(750, min_periods=200).mean().shift(1).fillna(0); CO = pd.DataFrame({n: (w * Q.c[list(w)]).sum(axis=1) * 2 for n, w in B.items()}); MA = pd.DataFrame({n: (w * Q.m[list(w)]).sum(axis=1) for n, w in B.items()})
# giorno dell'anno: numero del giorno lavorativo nell'anno, riportato a 260
s = pd.Series(1, Q.G); n0 = s.groupby(Q.G.year).cumsum(); nt = s.groupby(Q.G.year).transform("sum"); dy = pd.Series(np.where(n0 <= 130, n0, 260 - (nt - n0)), Q.G).reindex(g).to_numpy().astype(int); an = g.year.to_numpy(); S = {}
T = np.full((2022 - 1999, 261, len(nomi)), np.nan); x = R1.to_numpy()
for i in range(len(g)): T[an[i] - 1999, dy[i]] = np.where(np.isnan(T[an[i] - 1999, dy[i]]), x[i], T[an[i] - 1999, dy[i]] + x[i])
T2 = np.concatenate([T[:-1], T[1:, :20]], axis=1); T2 = np.nan_to_num(T2); cum = np.concatenate([np.zeros((T2.shape[0], 1, len(nomi))), np.cumsum(T2, axis=1)], axis=1); co = CO.groupby(an).mean().reindex(range(1999, 2021)).to_numpy(); ma = MA.groupby(an).mean().reindex(range(1999, 2021)).to_numpy()
def prova(soglia, LUN=(4, 6, 8, 12, 20), primo=2008, massimo=40):
    W = pd.DataFrame(0.0, g, COP); esiti = []; quanti = []
    for y in range(primo, 2021):
        cand = []
        for l in LUN:
            for a in range(1, 259):
                if a + l > 279: continue
                z = cum[1:y - 1999, a + l] - cum[1:y - 1999, a]           # anni 2000..y-1
                if a + l > 260: z = z[:-1]
                for lato in (1, -1):
                    m = lato * z.mean(0) - co[y - 2000] - ma[y - 2000] * l; t = m / (z.std(0, ddof=1) + 1e-9) * np.sqrt(len(z))
                    for j in np.flatnonzero(t > soglia): cand.append((t[j], nomi[j], lato, a, l))
        cand.sort(reverse=True); prese = []; 
        for t, p, lato, a, l in cand:
            if any(q == p and not (a + l <= a2 or a2 + l2 <= a) for _, q, _, a2, l2 in prese): continue
            prese.append((t, p, lato, a, l))
            if len(prese) >= massimo: break
        quanti.append(len(prese))
        for t, p, lato, a, l in prese:
            k = np.flatnonzero((an == y) & (dy >= a - 1) & (dy < a + l - 1)) if a + l <= 261 else np.flatnonzero(((an == y) & (dy >= a - 1)) | ((an == y + 1) & (dy < a + l - 261)))
            for q in B[p]: W.iloc[k, COP.index(q)] += lato * B[p][q].to_numpy()[k]
            if y < 2020 or a + l <= 260: esiti.append((y, p, lato, a, l, round(t, 1), lato * (cum[y - 1999, a + l, nomi.index(p)] - cum[y - 1999, a, nomi.index(p)]) - co[y - 2000, nomi.index(p)] - ma[y - 2000, nomi.index(p)] * l))
    return W, pd.DataFrame(esiti, columns="anno p lato da lun t netto".split()), quanti
if __name__ == "__main__":
    for so, LU in ((2.5, (4, 6, 8, 12, 20)), (3, (4, 6, 8, 12, 20)), (3.5, (4, 6, 8, 12, 20)), (4, (4, 6, 8, 12, 20)), (3, (8, 12)), (3, (20, 30)), (2.5, (20, 30, 40))):
        W, e, qn = prova(so, LU); k = W.abs().sum(axis=1); W = W.mul((5 / k).clip(upper=1), axis=0); n, l, lev = Q.conto(W); n = n["2008":]; y = n.groupby(n.index.year).sum() * 100
        print(so, LU, "prese l'anno", np.mean(qn), "guadagno medio per scelta (bp a 10% di rischio)", round(e.netto.mean() * 1e4, 1), "t", round(e.netto.mean() / e.netto.std() * np.sqrt(len(e)), 1), "| conto sh", sh(n), sh(n["2008":"2011"]), sh(n["2012":"2015"]), sh(n["2016":"2020"]), {int(a): round(b, 1) for a, b in y.items()}, "leva", round(lev["2008":].mean(), 1))
