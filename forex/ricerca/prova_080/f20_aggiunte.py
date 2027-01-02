"""Famiglia 20: cosa aggiunge alla notte del cambio di Londra: peso degli ultimi minuti, abitudine del tratto, movimento della giornata, ritardo d'entrata, avversione, covarianza."""
from forex.ricerca.prova_080.f19_stadi import *
import sys
R5 = lg(961) - lg(955); R25 = lg(955) - lg(930); F = lg(961) - lg(930)
def abit(e, u, n, dg=1): y = (dopo(lg(u)) if dg else lg(u)) - lg(e); return pd.DataFrame(y).rolling(n, min_periods=min(n, 150)).mean().shift(1).to_numpy()
if __name__ == "__main__":
    J = G10P; st = lambda n, *a, **k: print(f"{n:40s}", {x: v for x, v in giudica(*corsa(*a, **k)).items()}, flush=True)
    st("base", [-.25 * F], [962], 540, J)
    st("pesi 0.40 e 0.17", [-.40 * R5 - .17 * R25], [962], 540, J)
    st("pesi 0.35 e 0.20", [-.35 * R5 - .20 * R25], [962], 540, J)
    for n in (250, 500, 750):
        for s in (.3, .6, 1.0): st(f"abitudine {n} x{s}", [-.25 * F + s * abit(962, 540, n)], [962], 540, J)
    st("solo abitudine 500 x1", [1.0 * abit(962, 540, 500)], [962], 540, J)
    for k, b in ((480, -.02), (480, .02), (0, -.03), (0, .03)): st(f"giornata da {k} x{b}", [-.25 * F + b * (lg(930) - lg(max(k, 5)))], [962], 540, J)
    for d in (963, 964, 965, 970, 975, 990): st(f"entrata {d}", [-.25 * F * (1 - .1 * min(4, d - 962))], [d], 540, J)
    for b in (.1, .15, .2, .3, .35): st(f"pendenza {b}", [-b * F], [962], 540, J)
    for av in (8, 25, 40): st(f"avversione {av}", [-.25 * F], [962], 540, J, av=av)
    for n in (60, 250): st(f"covarianza {n}", [-.25 * F], [962], 540, J, n=n)
    for s in (.03, .3, .6): st(f"stringi {s}", [-.25 * F], [962], 540, J, stringi=s)
    st("spese doppie (quote e conto)", [-.25 * F], [962], 540, J, mult=2.0)
    for a in (900, 915, 945, 950): st(f"segnale da {a}", [-.25 * (lg(961) - lg(a))], [962], 540, J)
    for c in (2, 3): st(f"tetto {c}", [-.25 * F], [962], 540, J, tetto=float(c))
