"""Forma del segnale: peso della liquidità, memoria con decadimento, aggiunta dell'orologio, del giorno, del cambio di Londra."""
import sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.valute1 import *


def memoria(b, peso, mv=None, decad=None, ore=72, cm=True):
    """somma dei movimenti pesati delle ultime `ore`, con decadimento esponenziale se detto (mezza vita in ore di mercato)."""
    dr = b.DR * np.nan_to_num(np.asarray(peso, float))[:, None]
    if decad: m = pd.DataFrame(dr).ewm(halflife=12 * decad, adjust=False).mean().to_numpy()[np.maximum(b.k - 1 + 1, 0)] * 1000; m[~b.ok] = 0; m = m - m.sum(1, keepdims=True) / (m.shape[1] + 1) if cm else m; return m
    return b.mossa(peso, ore, cm)


if __name__ == "__main__":
    V = voti("EURUSD"); v = ((V.att + V.prof + V["diff"]) / 3).to_numpy(); sera = np.asarray((loc.hour >= 15) & (loc.hour < 19)); ny = np.asarray(loc.hour + loc.minute / 60); lo_ = np.asarray(G.tz_localize("UTC").tz_convert("Europe/London").hour); b = Banco(); f = lambda n, z, t=1, **k: scrivi(n, b.conto(z, t, **k))
    base = -b.zeta(b.mossa(v < .2, 72)); f("base 72 ore", base)
    for d in (12, 24, 36, 48, 72): f(f"decadimento mezza vita {d} ore", -b.zeta(memoria(b, v < .2, decad=d)))
    for n, p in {"peso lineare .3-v": np.clip(.3 - v, 0, 1), "peso lineare .25-v": np.clip(.25 - v, 0, 1), "peso morbido": 1 / (1 + np.exp((v - .2) / .03)), "v<.2 fuori sera": (v < .2) & ~sera, "v<.2 dentro sera": (v < .2) & sera, "sera v>=.2": (v >= .2) & sera, "sera": sera, "v<.2 o 15-17": (v < .2) | (sera & (ny < 17))}.items(): f(n, -b.zeta(b.mossa(p, 72)))
    s2 = b.zeta(b.mossa(v > .5, 24)); f("solo liquido seguito 24", s2, 3); s3 = b.zeta(b.mossa(v > .5, 72)); f("solo liquido seguito 72", s3, 1); f("base + .3 liquido", base + .3 * s3); f("base + .5 liquido", base + .5 * s3)
    fx = b.zeta(b.mossa((lo_ == 15), 24)); f("contro 15-16 di Londra 24 ore", -fx, 1); f("contro 15-16 di Londra 72", -b.zeta(b.mossa(lo_ == 15, 72)), 1); f("base + .5 Londra", base - .5 * b.zeta(b.mossa(lo_ == 15, 72)))
    for ta in (1, 2, 3, 6): f(f"taglio z a {ta}", -b.zeta(b.mossa(v < .2, 72), ta))
    for ba in (.05, .1, .2, .3): f(f"banda {ba}", base, 1, banda=ba)
    f("neutro", base, 1, neutro=True); f("rischio doppio", base, 1, rischio=.02); f("spese doppie", base, 1, mult=2)
