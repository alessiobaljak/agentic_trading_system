"""Robustezza del banco delle valute: soglia di liquidità, misure usate, memoria, durata, ora d'entrata, valute; e la stessa ricerca con i pesi spostati di giorni (segnali mescolati)."""
import itertools, sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.valute1 import *

if __name__ == "__main__":
    nomi = sys.argv[1].split(","); V = sum(voti(n) for n in nomi) / len(nomi); voto = {"a": V.att, "p": V.prof, "d": V["diff"], "a+p": (V.att + V.prof) / 2, "a+d": (V.att + V["diff"]) / 2, "p+d": (V.prof + V["diff"]) / 2, "a+p+d": (V.att + V.prof + V["diff"]) / 3}; voto = {k: v.to_numpy() for k, v in voto.items()}
    b = Banco(); T = lambda r: (lambda m: (m["t"], min(m["anni"])))(misura(r[0])); q = {}
    for k, v in voto.items():
        for so in (.1, .15, .2, .25, .3, .4): q[(k, so)] = T(b.conto(-b.zeta(b.mossa(v < so)), 4))[0]
    print("misura x soglia (t, tenuta 4)"); print(pd.Series(q).unstack().round(2).to_string())
    v = voto["a+p+d"]; q = {}
    for en in (17.5, 18, 18.5, 19, 19.5, 20, 21, 22, 23, 0, 2, 4, 7, 9, 11, 13, 15, 16):
        bb = Banco(en=en); z = bb.zeta(bb.mossa(v < .2)); q[en] = {t: T(bb.conto(-z, t))[0] for t in (2, 4, 6)}
    print("ora d'entrata x tenuta"); print(pd.DataFrame(q).round(1).to_string()); q = {}
    for ore in (12, 24, 48, 72):
        z = b.zeta(b.mossa(v < .2, ore)); q[ore] = {t: T(b.conto(-z, t))[0] for t in (1, 2, 3, 4, 5, 7, 10)}
    print("ore di memoria x tenuta"); print(pd.DataFrame(q).round(2).T.to_string())
    val7 = b.val; print("senza una valuta", {x: T((lambda bb: bb.conto(-bb.zeta(bb.mossa(v < .2)), 4))(Banco([y for y in val7 if y != x])))[0] for x in val7}, "con corone", T((lambda bb: bb.conto(-bb.zeta(bb.mossa(v < .2)), 4))(Banco(val7 + ["SEK", "NOK"]))))
    rng = np.random.default_rng(84); out = []
    for _ in range(60):
        gi = int(rng.integers(20, 1200)); w = np.roll(v < .2, gi * 288); out.append(T(b.conto(-np.roll(b.zeta(b.mossa(v < .2)), gi, 0), 4))[0])
    print("segnale spostato di giorni: t medio", round(np.mean(out), 2), "massimo", max(out)); ora = np.asarray(loc.hour * 12 + loc.minute // 5); out = []
    for _ in range(30): gi = int(rng.integers(20, 1200)); w = np.roll(v, gi * 288) < .2; out.append(T(b.conto(-b.zeta(b.mossa(w)), 4))[0])
    print("solo la liquidità presa da altri giorni (stessa ora circa):", round(np.mean(out), 2), "massimo", max(out), "vero", T(b.conto(-b.zeta(b.mossa(v < .2)), 4)))
