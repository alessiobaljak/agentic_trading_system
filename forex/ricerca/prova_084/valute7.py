"""Cinque valute sveglie di giorno in Europa e America (EUR GBP JPY CHF CAD): memoria, soglia morbida, finestre di confronto, ora; tabella dei t per vedere il pianoro."""
import sys, itertools, numpy as np, pandas as pd
from forex.ricerca.prova_084.valute1 import *

P7 = ["EUR", "GBP", "AUD", "NZD", "JPY", "CHF", "CAD"]; P5 = ["EUR", "GBP", "JPY", "CHF", "CAD"]; COL = [P7.index(x) for x in P5]
morb = lambda v, c=.2, s=.03: 1 / (1 + np.exp((v - c) / s))


def comp(nome, lis=6, gg=20, misure=("att", "prof", "diff")):
    o = off(nome); n = o["n"].clip(lower=1); v = {"att": np.log(n), "prof": np.log((o["qan"] + o["qvn"]).clip(lower=1e-6) / n), "diff": -np.log((o["dmn"] / n).clip(lower=1e-7))}
    return sum(v[k].rolling(lis, min_periods=1).mean().rolling(288 * gg, min_periods=288 * 5).rank(pct=True) for k in misure).to_numpy() / len(misure)


def segnale(b7, w, ore=72, taglio=3, media="7"):
    m = b7.mossa(w, ore, False); c = m.sum(1, keepdims=True) / 8 if media == "7" else m[:, COL].sum(1, keepdims=True) / 6; return -b7.zeta(m - c, taglio)


if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); R = lambda z, **k: misura(b5.conto(z[:, COL] if z.shape[1] == 7 else z, 1, **k)[0]); t = lambda z, **k: (lambda m: f"{m['t']:.2f}/{min(m['anni']):.0f}")(R(z, **k)); v = comp("EURUSD")
    print("soglia x larghezza", pd.DataFrame({s: {c: t(segnale(b7, morb(v, c, s))) for c in (.1, .15, .2, .25, .3, .35)} for s in (.001, .02, .04, .07)}).to_string(), sep="\n")
    print("ore x soglia", pd.DataFrame({c: {o: t(segnale(b7, morb(v, c), o)) for o in (24, 48, 72, 96, 120, 168)} for c in (.15, .2, .25)}).to_string(), sep="\n")
    print("lisciatura x giorni di confronto", pd.DataFrame({g: {l: t(segnale(b7, morb(comp("EURUSD", l, g)))) for l in (1, 3, 6, 12, 24)} for g in (5, 10, 20, 40, 60)}).to_string(), sep="\n")
    print("misure", {m: t(segnale(b7, morb(comp("EURUSD", 6, 20, m), c))) for m, c in ((("att",), .2), (("prof",), .15), (("diff",), .15), (("att", "prof"), .2), (("att", "diff"), .2), (("prof", "diff"), .2), (("att", "prof", "diff"), .2))}, "media a 5", t(segnale(b7, morb(v), media="5")), "taglio 1, 2, 6", [t(segnale(b7, morb(v), taglio=q)) for q in (1, 2, 6)])
    for n, z in {"5 valute": segnale(b7, morb(v)), "5 valute 96 ore": segnale(b7, morb(v), 96)}.items(): scrivi(n, b5.conto(z[:, COL], 1)); scrivi(n + " rischio doppio", b5.conto(z[:, COL], 1, rischio=.02)); scrivi(n + " spese doppie", b5.conto(z[:, COL], 1, mult=2))
