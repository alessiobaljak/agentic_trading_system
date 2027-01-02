"""La stessa ricerca (360 forme) su segnali mescolati e, per gli anni veri, la forma migliore scelta su quattro anni e guardata sul quinto."""
import itertools, sys, numpy as np, pandas as pd
from forex.ricerca.esame import giorni_efficaci
from forex.ricerca.prova_084.valute7 import *

if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); tr = lambda x: x.mean() / x.std() * np.sqrt(giorni_efficaci(x)); voci = [("att",), ("prof",), ("diff",), ("att", "prof"), ("att", "diff"), ("prof", "diff"), ("att", "prof", "diff")]; VV = {m: comp("EURUSD", 6, 20, m) for m in voci}
    forme = list(itertools.product(voci, (.1, .15, .2, .25, .3), (24, 48, 72, 96, 120), (5, 7))); rng = np.random.default_rng(84); X, ZZ = {}, {}
    def giro(VV, spost=0):
        out = {}
        for m, c, o in itertools.product(voci, (.1, .15, .2, .25, .3), (24, 48, 72, 96, 120)):
            z = segnale(b7, morb(VV[m], c), o) if not spost else np.roll(ZZ[(m, c, o)], spost, 0)
            if not spost and VV is VERO: ZZ[(m, c, o)] = z
            out[(m, c, o, 5)] = b5.conto(z[:, COL], 1)[0]; out[(m, c, o, 7)] = b7.conto(z, 1)[0]
        return out
    VERO = VV; X = giro(VERO); T = pd.Series({k: tr(x) for k, x in X.items()}); print("vere:", len(T), "t medio", round(T.mean(), 2), "mediana", round(T.median(), 2), "massimo", round(T.max(), 2), "sopra 3:", int((T > 3).sum()), "con ogni anno in guadagno:", sum(min(x[ANNI == a].sum() for a in range(2016, 2021)) > 0 for x in X.values())); print("migliore", T.idxmax())
    fuori = {}
    for a in range(2016, 2021): k = max(X, key=lambda q: tr(X[q][ANNI != a])); fuori[a] = (k, round(100 * X[k][ANNI == a].sum(), 1))
    print("scelta su quattro anni, risultato sul quinto:"); [print("  ", a, v) for a, v in fuori.items()]
    M = []
    for _ in range(20): gi = int(rng.integers(30, len(GG) - 30)); q = giro(VERO, gi); t = [tr(x) for x in q.values()]; M.append((max(t), np.median(t), max(q.values(), key=tr).sum() * 20))
    M = np.array(M); print("segnale spostato di giorni, 20 ricerche uguali: migliore t, media", M[:, 0].mean().round(2), "massimo", M[:, 0].max().round(2), "mediana delle forme", M[:, 1].mean().round(2), "punti l'anno della migliore, media", M[:, 2].mean().round(1))
    M = []
    for _ in range(6): gi = int(rng.integers(30, len(GG) - 30)) * 288; t = [tr(x) for x in giro({m: np.roll(v, gi) for m, v in VERO.items()}).values()]; M.append((max(t), np.median(t)))
    M = np.array(M); print("voto di liquidità preso da altri giorni (resta solo l'orologio): migliore t", M[:, 0].round(2).tolist(), "mediana", M[:, 1].round(2).tolist())
