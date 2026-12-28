"""Revisione della prova 210: sensibilita' della V0 (giorno d'entrata, soglia, vendita, spese) con il motore del revisore."""
import sys, numpy as np, pandas as pd, rifai as R
def riga(nome, L, **kw):
    out = []; ex = []
    for per in (1, 2):
        v, s, rr, r, _ = R.conto([p for p in L if (p["mod"].year < 2016) == (per == 1)], per, **kw); out += [f"{100*v[0]:.2f}/{100*v[1]:.1f}"]; ex += [x["oltre"] for x in rr]
    ex = np.array(ex); print(f"{nome:26s} {out[0]:>12s} {out[1]:>12s}  n {len(ex)} media {100*ex.mean():.2f}% t {ex.mean()/(ex.std(ddof=1)/len(ex)**.5):.2f} sopra {(ex>0).sum()}")
if __name__ == "__main__":
    print("SPY 7.29/-55.2 14.41/-33.7"); N = list(R.OFF)
    for k in (4, 5, 6, 7, 8, 9, 10, 12): riga(f"entrata {k} sedute prima", [R.prepara(n, k=k) for n in N])
    for s in (.01, .02, .04, .05, .06): riga(f"soglia {s:.0%}", [R.prepara(n, soglia=s) for n in N])
    for a in (1, 3, 6, 7, 8, 10, 15): riga(f"vendita alla seduta {a}", [R.prepara(n, attesa=a) for n in N])
