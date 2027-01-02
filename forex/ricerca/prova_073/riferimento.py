"""Prova 073: lo stesso programma riscritto in modo semplice e lento, per controllare motore.cpp su un tratto breve. Stampa anche i cinque fatti da controllare a mano.
Uso: python3 -m forex.ricerca.prova_073.riferimento <coppia> <fine aaaa-mm-gg> <versione>"""
from __future__ import annotations
import math
import sys
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_073.calcolo import prepara, simula

FASCE_LUNGO = [(1, 1, 1, 1), (.75, 1.5, .75, .75), (.5, 2, .5, .5)]
FASCE_CORTO = [(1, 1, 1, 1), (1.5, .75, .75, .75), (2, .5, .5, .5)]


class Conta:
    def __init__(s, d, su, giu, ssu, sgiu, p, verso=1):
        s.su, s.giu, s.ssu, s.sgiu, s.verso, s.est, s.rif = su * d, giu * d, ssu * d, sgiu * d, verso, p, p

    def livelli(s):
        if s.verso == 1: return s.est * math.exp(-s.giu), s.rif * math.exp(s.ssu)
        return s.est * math.exp(s.su), s.rif * math.exp(-s.sgiu)

    def passo(s, p):
        cambio, scatto = s.livelli()
        if s.verso == -1:
            if p >= cambio: s.verso, s.est, s.rif = 1, p, p; return 1
            if p < s.est:
                s.est = p
                if p < scatto: s.rif = p; return 2
        else:
            if p <= cambio: s.verso, s.est, s.rif = -1, p, p; return 1
            if p > s.est:
                s.est = p
                if p > scatto: s.rif = p; return 2
        return 0


def fi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))


class Operatore:
    def __init__(s, lato, d, p0):
        s.lato, s.d = lato, d
        s.c = [Conta(d, *x, p0) for x in (FASCE_LUNGO if lato == 1 else FASCE_CORTO)]
        s.ag = Conta(d, 1, 1, 2.525729, 2.525729, p0, -1); s.mem = s.liq = 0.0
        s.pezzi, s.ordini, s.ric, s.ob, s.via, s.attesa, s.acc = [], {}, 0.0, 0.0, False, 0, [0, 0, 0]

    def inv(s): return round(sum(z["s"] for z in s.pezzi), 6)
    def fascia(s): return 0 if s.inv() < 15 else 1 if s.inv() < 30 else 2

    def ric_al(s, liv): return [z for z in s.pezzi if (z["liv"] - liv) * (-s.lato) >= s.d * z["liv"]]

    def metti(s):
        c = s.c[s.fascia()]; cambio, scatto = c.livelli(); basso, alto = min(cambio, scatto), max(cambio, scatto)
        base = 1 if s.inv() < 15 else .5 if s.inv() < 30 else .25
        g = base * (1 if s.liq >= .5 else .5 if s.liq >= .1 else .1)
        apre, chiude = (1, -1) if s.lato == 1 else (-1, 1)
        liv = {1: basso, -1: alto}
        s.ordini, s.attesa = {apre: dict(liv=liv[apre], s=g, cambio=liv[apre] == cambio)}, 0
        if s.pezzi:
            r = s.ric_al(liv[chiude])
            if r: s.ordini[chiude] = dict(liv=liv[chiude], s=sum(z["s"] for z in r), cambio=liv[chiude] == cambio)


def gira(x, versione):
    ops = None; chiusi = []; totale = 0.0; rifiuti = 0; obiettivi = []
    o, h, l, c, diff, m, sk, blocc, g, q = (x[k] for k in ("o", "h", "l", "c", "diff", "m", "sk", "blocc", "g", "q"))
    comm = spese.RICARICO / 2
    idx = {0: [0.0, 0.0], 1: [0.0, 0.0]}          # interessi cumulati per lato: (differenza dei tassi, margine)
    ops = [Operatore(lato, d, o[0]) for lato in (1, -1) for d in (.0025, .005, .01, .015)]
    ultimo = o[0]; giorno = 0

    def notte(k):
        for j in (0, 1):
            idx[j][0] += ultimo * q[k] * x["rt"][k, j]; idx[j][1] += ultimo * q[k] * x["rm"][k, j]

    def chiudi(op, z, prezzo, i, modo, k):
        j = 0 if op.lato == 1 else 1
        v = z["s"] * q[k] / z["qe"]; r = prezzo / z["liv"]
        merc = 0.0; usc = v * r
        if modo == 2:
            merc = v * r * (sk[i] if op.lato == 1 else (1 + m[i]) * (1 + sk[i]) - 1)
            usc = v * r * (1 - sk[i]) if op.lato == 1 else v * r * (1 + m[i]) * (1 + sk[i])
        w = z["s"] / (z["liv"] * z["qe"])
        chiusi.append(dict(z, t1=i, stato=modo, lordo=v * op.lato * (r - 1), comm=(z["s"] + usc) * comm, mercato=merc,
                           tasso=w * (idx[j][0] - z["i0"]), margine=w * (idx[j][1] - z["j0"]), prezzo_uscita=prezzo, q1=q[k]))

    def prezzo(op, p, i, k, opera):
        nonlocal totale, rifiuti
        ag = op.ag
        e = ag.passo(p)
        if e:
            a = math.exp(-2 / 51); p0 = math.exp(-2.525729)
            H1 = -p0 * math.log(p0) - (1 - p0) * math.log(1 - p0)
            H2 = p0 * math.log(p0) ** 2 - (1 - p0) * math.log(1 - p0) ** 2 - H1 ** 2
            op.mem = a * (0.08338161 if e == 1 else 2.525729) + (1 - a) * op.mem
            op.liq = 1 - fi(math.sqrt(50) * (op.mem - H1) / math.sqrt(H2))
        ev = [cc.passo(p) for cc in op.c]
        if not opera: return
        if not op.via: op.via = True; op.metti(); return
        if op.attesa:
            op.acc = [a or b for a, b in zip(op.acc, ev)]; ev = op.acc
        buy, sell = op.ordini.get(1), op.ordini.get(-1)
        d = None
        if buy and not blocc[i] and p * (1 + m[i]) <= buy["liv"] * (1 - diff[i]): d = 1
        elif sell and p >= sell["liv"] * (1 + diff[i]): d = -1

        def dopo():
            nonlocal totale
            f = op.fascia()
            if ev[f]: op.metti(); return
            if versione != 3 and op.pezzi and op.ric + sum(op.lato * (p - z["liv"]) / z["liv"] * z["s"] for z in op.pezzi) >= op.ob:
                aperto = sum(op.lato * (p - z["liv"]) / z["liv"] * z["s"] for z in op.pezzi)
                obiettivi.append(dict(t=i, lato=op.lato, soglia=op.d, prezzo=p, richiusi=op.ric, aperto=aperto, n=len(op.pezzi), obiettivo=op.ob))
                for z in op.pezzi: chiudi(op, z, p, i, 2, k); totale -= z["s"]
                op.pezzi, op.ric = [], 0.0; op.metti(); return
            liv = op.c[f].livelli()[0]
            for lato_ord in (1, -1):
                w = op.ordini.get(lato_ord)
                chiude = lato_ord != op.lato
                if not w or not w["cambio"] or not (not chiude or len(op.pezzi) > 1): continue
                if (liv - w["liv"]) * lato_ord <= 0: continue
                if chiude:
                    r = op.ric_al(liv)
                    if r: w.update(liv=liv, s=sum(z["s"] for z in r))
                    else: del op.ordini[lato_ord]
                else: w["liv"] = liv

        if d:
            op.attesa = 0; w = op.ordini[d]
            if d == op.lato:
                if totale + w["s"] > 104 + 1e-6: del op.ordini[d]; rifiuti += 1; dopo(); return
                j = 0 if op.lato == 1 else 1
                if not op.pezzi: op.ob = op.d * (1 if versione == 2 else w["s"])
                op.pezzi.append(dict(t0=i, liv=w["liv"], s=w["s"], qe=q[k], i0=idx[j][0], j0=idx[j][1], lato=op.lato, soglia=op.d))
                totale += w["s"]; del op.ordini[d]
            else:
                r = op.ric_al(w["liv"])
                for z in r:
                    op.ric += op.lato * (w["liv"] - z["liv"]) / z["liv"] * z["s"]
                    chiudi(op, z, w["liv"], i, 1, k); totale -= z["s"]
                op.pezzi = [z for z in op.pezzi if all(z is not y for y in r)]
                del op.ordini[d]
            if not op.pezzi: op.ric, op.ordini = 0.0, {}
            op.ordini.pop(-d, None)
            dopo(); return
        if op.attesa:
            w = op.ordini[op.attesa]
            if not (p >= w["liv"] * (1 + diff[i]) if op.attesa == 1 else p <= w["liv"] * (1 - diff[i])): return
            altro = 0
            if op.attesa == 1 and sell and p >= sell["liv"]: altro = -1
            if op.attesa == -1 and buy and p <= buy["liv"]: altro = 1
            op.attesa = altro
            if altro: op.acc = list(ev); return
            dopo(); return
        if buy and p <= buy["liv"]: op.attesa = 1; op.acc = list(ev); return
        if sell and p >= sell["liv"]: op.attesa = -1; op.acc = list(ev); return
        dopo()

    for i in range(len(o)):
        while giorno < g[i]: notte(giorno); giorno += 1
        opera = i >= x["inizio"]
        for op in ops:
            prezzo(op, o[i], i, giorno, opera)
            a = o[i]
            for b in ((h[i], l[i], c[i]) if op.lato == 1 else (l[i], h[i], c[i])):
                if a != b:
                    n = math.ceil(abs(b / a - 1) / 0.00005)
                    for jj in range(1, n): prezzo(op, a + (b - a) * jj / n, i, giorno, opera)
                    prezzo(op, b, i, giorno, opera)
                a = b
        ultimo = c[i]
    while giorno <= g[-1]: notte(giorno); giorno += 1
    aperti = [dict(z) for op in ops for z in op.pezzi]
    return chiusi, aperti, rifiuti, obiettivi


def main():
    coppia, fine, versione = sys.argv[1], pd.Timestamp(sys.argv[2]), int(sys.argv[3])
    x = prepara(coppia, anni=(2015, 2016))
    ng = int(np.searchsorted(x["cal"], fine, "right")); n = int(np.searchsorted(x["g"], ng, "left"));
    y = {k: (v[:n] if isinstance(v, np.ndarray) and len(v) == len(x["o"]) else v) for k, v in x.items()}
    for k in ("q", "rt", "rm", "rl"): y[k] = x[k][:ng]
    y["t"] = x["t"][:n]
    chiusi, aperti, rif, obiettivi = gira(y, versione)
    out = simula(y["o"], y["h"], y["l"], y["c"], y["diff"], y["m"], y["sk"], y["blocc"], y["g"], ng, y["q"], y["rt"], y["rm"], y["rl"], y["inizio"], versione, spese.RICARICO / 2)
    r = out["rec"]; rc = r[r["stato"] < 3]
    print(f"chiusi: semplice {len(chiusi)} motore {len(rc)}; aperti: {len(aperti)} / {len(r) - len(rc)}; rifiuti {rif} / {out['conti'][1]}; per obiettivo {sum(z['stato'] == 2 for z in chiusi)} / {(rc['stato'] == 2).sum()}")
    for nome in ("lordo", "comm", "mercato", "tasso", "margine"):
        print(f"  {nome}: {sum(z[nome] for z in chiusi):.10f} / {rc[nome].sum():.10f}")
    if len(chiusi) == len(rc):
        diversi = sum((z["t0"], z["t1"], round(z["s"] * 40)) != (int(a["t0"]), int(a["t1"]), int(a["s"])) for z, a in zip(chiusi, rc))
        print(f"  pezzi con minuto o grandezza diversi: {diversi}")
    t = y["t"]
    def nota(titolo, z):
        i0, i1 = z["t0"], z["t1"]
        print(f"[{titolo}] lato {z['lato']} soglia {z['soglia']} s {z['s']}: entrata {t[i0]} livello {z['liv']:.6f} minuto O/H/L/C {y['o'][i0]:.5f} {y['h'][i0]:.5f} {y['l'][i0]:.5f} {y['c'][i0]:.5f} diff {y['diff'][i0]:.6f}")
        print(f"    uscita {t[i1]} a {z['prezzo_uscita']:.6f} O/H/L/C {y['o'][i1]:.5f} {y['h'][i1]:.5f} {y['l'][i1]:.5f} {y['c'][i1]:.5f} diff {y['diff'][i1]:.6f} m {y['m'][i1]:.6f} sk {y['sk'][i1]:.5f} lordo {z['lordo']:.8f} comm {z['comm']:.8f} mercato {z['mercato']:.8f} tasso {z['tasso']:.9f} margine {z['margine']:.9f} q {z['qe']:.5f} {z['q1']:.5f}")
    for z in obiettivi[:1] + [z for z in obiettivi if z["n"] > 2][:1]:
        print(f"[chiusura per obiettivo] {t[z['t']]} lato {z['lato']} soglia {z['soglia']} pezzi {z['n']} a {z['prezzo']:.6f}: richiusi {z['richiusi']:.8f} + aperti {z['aperto']:.8f} >= obiettivo {z['obiettivo']:.8f}")
    for titolo, cond in (("acquisto richiuso", lambda z: z["lato"] == 1 and z["stato"] == 1), ("vendita richiusa", lambda z: z["lato"] == -1 and z["stato"] == 1),
                         ("obiettivo", lambda z: z["stato"] == 2), ("con una notte", lambda z: y["g"][z["t1"]] - y["g"][z["t0"]] == 1)):
        z = next((z for z in chiusi if cond(z)), None)
        if z:
            nota(titolo, z)
            if titolo == "con una notte":
                k = y["g"][z["t0"]]; ult = y["c"][np.searchsorted(y["g"], k, "right") - 1]
                print(f"    notte del {x['cal'][k].date()}: ultimo prezzo {ult:.5f} tasso {y['rt'][k]} margine {y['rm'][k]}")


if __name__ == "__main__":
    main()
