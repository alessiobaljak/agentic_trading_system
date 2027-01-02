"""Parametri della V0 spostati di 10 e 20%, VIX piu' vecchio, altra mediana, altri tassi e commissioni; scorrimenti dentro sottoperiodi."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, pandas as pd
import base as b
t = b.titoli(); notti = pd.DatetimeIndex(sorted(t.g.unique())); c = b.contanti(notti); Y = notti.year; sp = b.spy(notti)
def riga(nome, m, **kw):
    x, s = b.rifai(t, m, c, **kw); a = b.anni(x); f = b.rifai(t, pd.Series(m.mean(), index=notti), c, **kw)[0]; ol = b.anni(x - c)
    print(f"{nome:44s} m {m.mean():.3f} V0 {100*b.annuo(x):6.2f} fissa {100*b.annuo(f):6.2f} discesa {100*b.discesa(x):6.2f} t {b.t_robusto(x-c):.2f} tagliate {int(s.tagliata.sum()):3d} debito {s.debito.sum():.0f}$ | senza 20-21 {100*b.annuo(x[~Y.isin([2020,2021])]):5.2f} | oltre interessi 2018-24", [round(v, 1) for v in ol.values()])
S = lambda **kw: b.somma_v0(notti, **kw)[0]
riga("V0", S())
for tt in (1.52, 1.71, 2.0, 2.09, 2.28): riga(f"tetto {tt}", S(tetto=tt))
for k in (.8, .9, 1.1, 1.2): riga(f"VIX/mediana per {k}", S(scala=k))
for r in (2, 3, 6): riga(f"VIX di {r} sedute prima", S(ritardo=r))
for i in ("2004-01-01", "2010-01-01"): riga(f"mediana dal {i[:4]}", S(inizio=i))
for f in (252, 756, 1260): riga(f"mediana delle ultime {f} sedute", S(finestra=f))
riga("senza pavimento a 1 (scende sotto)", S(pavimento=0.0))
riga("prestito corti 0%", S(), prestito=0.0); riga("prestito corti 10%", S(), prestito=.10)
riga("commissione 0,0040", S(), asta=.0040); riga("commissione 0,0050", S(), asta=.0050); riga("commissione 0,0065", S(), asta=.0065); riga("senza commissione", S(), asta=0.0)
riga("contanti senza interessi", S(), interessi_contanti=False)
# scorrimenti: tutto, e solo dentro gli anni senza 2020-21
m = S(); k1 = pd.Series(1.0, index=notti)
# veloce: guadagno per unita' (lineare in m) come nella serie, poi composto
u = (b.rifai(t, k1, c * 0)[0]).to_numpy(); mm = m.to_numpy(); cc = c.to_numpy(); rng = np.random.default_rng(1)
for nome, i in (("tutto", np.ones(len(u), bool)), ("senza 2020-21", ~Y.isin([2020, 2021])), ("senza 2020", Y != 2020), ("2021-24", Y >= 2021), ("2022-24", Y >= 2022)):
    a, w, d = u[i], mm[i], cc[i]; g = lambda z: np.log1p(a * z + d * (1 - z / 2)).sum(); v = g(w); P = [g(np.roll(w, int(h))) for h in rng.integers(20, len(w) - 20, 5000)]; print("scorrimenti", nome, "pari o sopra la vera", round(100 * np.mean(np.array(P) >= v), 1), "su 100")
