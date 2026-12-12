"""Prova 19: controllo indipendente del motore e dei segnali. Riscrive a mano, riga per riga e con cicli semplici (senza matrici), sette varianti e confronta
con il codice vettoriale su un campione di righe: ogni differenza e' un errore. Lancio:  python3 -m stock.ricerca.prova_019.controllo_indipendente"""
from __future__ import annotations

import sys

import numpy as np

from stock.ricerca.prova_019 import motore as mt, segnali as sg
from stock.ricerca.prova_019.griglia import griglia
from stock.ricerca.prova_019.pannello import carica

F = 389


def esce(P, r, e, lato, x=F, stop=None, target=None, tadd=None, limite=False):
    """Riferimento: ritorna (p_in, p_out) oppure None se il limite non si esegue."""
    O, H, L, C = (P.O[r].astype(float), P.H[r].astype(float), P.L[r].astype(float), P.C[r].astype(float))
    if limite:
        lim = float(C[e - 1]); f = None
        for b in (e, e + 1, e + 2):
            if (lato > 0 and L[b] < lim) or (lato < 0 and H[b] > lim):
                f = b; break
        if f is None:
            return None
        p_in, s0 = lim, f + 1
    else:
        p_in, s0 = float(O[e]), e
    tg = target if target is not None else (p_in + lato * tadd if tadd is not None else None)
    ultimo = 388 if x >= F else x - 1
    for b in range(s0, ultimo + 1):
        if stop is not None:
            if lato > 0 and L[b] <= stop:
                return p_in, (float(O[b]) if O[b] <= stop else stop)
            if lato < 0 and H[b] >= stop:
                return p_in, (float(O[b]) if O[b] >= stop else stop)
        if tg is not None:
            if (lato > 0 and H[b] >= tg + 0.01 - 1e-4) or (lato < 0 and L[b] <= tg - 0.01 + 1e-4):
                return p_in, tg
    return p_in, float(C[388]) if x >= F else float(O[x])


def ref_orb(P, r, R, uscita):
    O, H, L, C = P.O[r], P.H[r], P.L[r], P.C[r]
    hi, lo = float(H[:R].max()), float(L[:R].min())
    if (hi - lo) / O[0] < 0.001:
        return None
    for j in range(R, 330):
        if C[j] > hi or C[j] < lo:
            lato = 1 if C[j] > hi else -1
            e = j + 1
            if uscita == "stop_estremo_obiettivo2":
                return e, lato, dict(stop=lo if lato > 0 else hi, tadd=2 * (hi - lo))
            return e, lato, {}
    return None


def ref_falsa(P, r, R, F_, bers):
    O, H, L, C = P.O[r], P.H[r], P.L[r], P.C[r]
    hi, lo = float(H[:R].max()), float(L[:R].min())
    if (hi - lo) / O[0] < 0.001:
        return None
    for j in range(R, 301):
        if C[j] > hi or C[j] < lo:
            su = C[j] > hi
            for m in range(j + 1, min(j + F_, 388) + 1):
                if lo <= C[m] <= hi:
                    ext = float(H[j:m + 1].max()) if su else float(L[j:m + 1].min())
                    lato = -1 if su else 1
                    tg = (hi + lo) / 2 if bers == "centro" else (lo if su else hi)
                    if (lato > 0 and C[m] >= tg) or (lato < 0 and C[m] <= tg):
                        return None
                    return m + 1, lato, dict(stop=ext, target=tg)
            return None
    return None


def ref_vwap(P, r, th, verso):
    C, V, VW, U = P.C[r].astype(float), P.V[r].astype(float), P.VW[r].astype(float), float(P.U[r])
    cum_pv, cum_v, vw = 0.0, 0.0, []
    for k in range(390):
        cum_pv += VW[k] * V[k]; cum_v += V[k]
        vw.append(cum_pv / cum_v if cum_v > 0 else C[k])
    for k in range(30, 331):
        x = (C[k - 1] - vw[k - 1]) / (U * C[k - 1])
        if abs(x) >= th:
            lato = (1 if x > 0 else -1) * (1 if verso == "con" else -1)
            xe = F
            for m in range(k, 389):
                if (C[m] - vw[m]) * np.sign(x) < 0:
                    xe = min(m + 1, F); break
            return k, lato, dict(x=xe)
    return None


def ref_impulso(P, r, L, th, h, verso, vol):
    O, C, U = P.O[r], P.C[r], float(P.U[r])
    for k in range(30, 331):
        x = C[k - 1] / O[k - L] - 1
        if abs(x) >= th * U:
            if vol == "si":
                num = float(P.V[r, k - L:k].sum()); den = float(np.nansum(P.NV[r, k - L:k]))
                if not (den > 0 and np.isfinite(P.NV[r, k - L]) and num / den >= 3):
                    return None
            return k, (1 if x > 0 else -1) * (1 if verso == "con" else -1), dict(x=k + h)
    return None


def ref_livelli(P, r, liv, verso, uscita, ini):
    C, O = P.C[r], P.O[r]
    for j in range(ini, 330):
        if liv == "massimo_minimo":
            su = C[j - 1] <= P.PDH[r] and C[j] > P.PDH[r]
            giu = C[j - 1] >= P.PDL[r] and C[j] < P.PDL[r]
            d = 1 if su else (-1 if giu else 0)
        else:
            yc = P.PDC[r]
            d = 0
            if O[0] > yc and C[j - 1] > yc and C[j] < yc:
                d = -1
            if O[0] < yc and C[j - 1] < yc and C[j] > yc:
                d = 1
        if d:
            return j + 1, d * (1 if verso == "con" else -1), dict(x=F if uscita == "fine" else j + 1 + 60)
    return None


def ref_salto_riemp(P, r, th, e, verso):
    g, U = float(P.g[r]), float(P.U[r])
    if abs(g) < th * U:
        return None
    lato = -np.sign(g) if verso == "contro" else np.sign(g)
    tg = float(P.PDC[r])
    if (lato > 0 and P.C[r, e - 1] >= tg) or (lato < 0 and P.C[r, e - 1] <= tg):
        return None
    return e, lato, dict(target=tg)


def ref_minuto(P, r, th, caso, h):
    O, C, U = P.O[r], P.C[r], float(P.U[r])
    for j in range(10, 330):
        mov = C[j] / O[j] - 1
        if abs(mov) >= th * U:
            nv = P.NV[r, j]
            if not nv > 0:
                return None
            rho = P.V[r, j] / nv
            if caso.startswith("notizia") and not rho >= 5:
                return None
            if caso.startswith("senza") and not rho < 2:
                return None
            sg_ = 1 if mov > 0 else -1
            return j + 1, (sg_ if caso.endswith("_con") else -sg_), dict(x=j + 1 + h)
    return None


def ref_volapert(P, r, M, rho, verso, uscita):
    O, C, U = P.O[r], P.C[r], float(P.U[r])
    num = float(P.V[r, :M].sum()); den = float(np.nansum(P.NV[r, :M]))
    x = C[M - 1] / O[0] - 1
    if not (den > 0 and np.isfinite(P.NV[r, 0]) and num / den >= rho and abs(x) >= 0.2 * U):
        return None
    return M, (1 if x > 0 else -1) * (1 if verso == "con" else -1), dict(x=F if uscita == "fine" else M + 60)


def ref_coda(P, r, segnale, e, filtro, verso):
    O, C, U = P.O[r], P.C[r], float(P.U[r])
    s1, s2 = C[29] / O[0] - 1, C[359] / O[330] - 1
    s = {"prima_mezz_ora": s1, "penultima_mezz_ora": s2, "somma": s1 + s2}[segnale]
    if s == 0 or (filtro == "grandi" and abs(s) < 0.25 * U):
        return None
    return e, (1 if s > 0 else -1) * (1 if verso == "con" else -1), {}


def confronta(P, nome, v, rif, campione, limite=False):
    pc = sg.piano(P, v)
    op = mt.operazioni(P, pc["r"], pc["e"], pc["lato"], x=pc["x"], stop=pc["stop"], target=pc["target"], target_add=pc["target_add"], limite=limite)
    pos = {int(rr): i for i, rr in enumerate(pc["r"])}
    errori, n_ok = 0, 0
    for r in campione:
        a = rif(r)
        if a is None:
            if r in pos:
                errori += 1; print(nome, "riga", r, "il codice opera, il riferimento no")
            continue
        e, lato, kw = a
        if r not in pos:
            errori += 1; print(nome, "riga", r, "il riferimento opera, il codice no"); continue
        i = pos[r]
        if pc["e"][i] != e or pc["lato"][i] != lato:
            errori += 1; print(nome, "riga", r, "entrata/verso diversi", pc["e"][i], e, pc["lato"][i], lato); continue
        res = esce(P, r, e, lato, limite=limite, **kw)
        if res is None:
            if op["eseguita"][i]:
                errori += 1; print(nome, "riga", r, "limite: il codice esegue, il riferimento no")
            continue
        if not op["eseguita"][i]:
            errori += 1; print(nome, "riga", r, "limite: il riferimento esegue, il codice no"); continue
        p_in, p_out = res
        if abs(op["p_out_rel"][i] - p_out / p_in) > 1e-6:
            errori += 1; print(nome, "riga", r, "uscita diversa", op["p_out_rel"][i], p_out / p_in)
        else:
            n_ok += 1
    return errori, n_ok


def main():
    P = carica()
    rng = np.random.default_rng(19)
    campione = [int(i) for i in rng.choice(P.n, size=min(1500, P.n), replace=False)]
    g = {v["nome"]: v for v in griglia()}
    prove = [
        ("ORB stop+obiettivo", "ORB|R=15|filtro=nessuno|uscita=stop_estremo_obiettivo2|direz=tutte|verso=con", lambda r: ref_orb(P, r, 15, "stop_estremo_obiettivo2"), False),
        ("FALSA centro", "FALSA|R=5|F=15|bersaglio=centro|verso=contro", lambda r: ref_falsa(P, r, 5, 15, "centro"), False),
        ("FALSA altro estremo limite", "FALSA|R=15|F=5|bersaglio=altro_estremo|verso=contro|LIMITE", lambda r: ref_falsa(P, r, 15, 5, "altro_estremo"), True),
        ("VWAP rientro", "VWAP|forma=singolo|soglia=0.5|uscita=rientro|verso=contro", lambda r: ref_vwap(P, r, 0.5, "contro"), False),
        ("IMPULSO volume", "IMPULSO|L=15|soglia=0.25|tenuta=60|verso=contro|volume=si", lambda r: ref_impulso(P, r, 15, 0.25, 60, "contro", "si"), False),
        ("IMPULSO limite", "IMPULSO|L=5|soglia=0.5|tenuta=15|verso=contro|volume=no|LIMITE", lambda r: ref_impulso(P, r, 5, 0.5, 15, "contro", "no"), True),
        ("LIVELLI massimo-minimo", "LIVELLI|livello=massimo_minimo|verso=con|uscita=60|inizio=5", lambda r: ref_livelli(P, r, "massimo_minimo", "con", "60", 5), False),
        ("LIVELLI chiusura", "LIVELLI|livello=chiusura|verso=contro|uscita=fine|inizio=30", lambda r: ref_livelli(P, r, "chiusura", "contro", "fine", 30), False),
        ("MINUTO notizia contro", "MINUTO|soglia=0.1|caso=notizia_contro|tenuta=15|verso=contro", lambda r: ref_minuto(P, r, 0.1, "notizia_contro", 15), False),
        ("MINUTO senza notizia con", "MINUTO|soglia=0.2|caso=senza_notizia_con|tenuta=60|verso=con", lambda r: ref_minuto(P, r, 0.2, "senza_notizia_con", 60), False),
        ("VOLAPERT", "VOLAPERT|M=15|rho=2|verso=contro|uscita=60", lambda r: ref_volapert(P, r, 15, 2, "contro", "60"), False),
        ("CODA somma", "CODA|segnale=somma|entrata=375|filtro=grandi|verso=contro", lambda r: ref_coda(P, r, "somma", 375, "grandi", "contro"), False),
        ("SALTO riempimento", "SALTO|forma=singolo|soglia=0.25|entrata=5|uscita=riempimento|verso=contro", lambda r: ref_salto_riemp(P, r, 0.25, 5, "contro"), False),
    ]
    tot_err = 0
    for titolo, nome, rif, lim in prove:
        v = g[nome]
        # il campione e' piu' ricco di operazioni se si prendono anche righe che il codice fa operare
        pc = sg.piano(P, v)
        extra = [int(x) for x in pc["r"][:300]]
        err, ok = confronta(P, titolo, v, rif, sorted(set(campione) | set(extra)), limite=lim)
        print(f"{titolo:30s} errori {err}, operazioni confrontate uguali {ok}")
        tot_err += err
    # classifica: controllo con pandas (salto d'apertura, contro, entrata 5, 60 minuti)
    import pandas as pd
    pc = sg.piano(P, g["SALTO|forma=classifica|entrata=5|uscita=60|verso=contro"])
    d = pd.DataFrame({"r": np.arange(P.n), "day": P.day, "v": P.g / P.U, "az": P.azione}).query("az")
    atteso_v, atteso_c = set(), set()
    for _, x in d.groupby("day"):
        if len(x) < 20:
            continue
        x = x.sort_values(["v", "r"])
        atteso_c |= set(x["r"].iloc[:5]); atteso_v |= set(x["r"].iloc[-5:])
    got_c = {int(r) for r, l in zip(pc["r"], pc["lato"]) if l > 0}; got_v = {int(r) for r, l in zip(pc["r"], pc["lato"]) if l < 0}
    err = int(got_c != atteso_c) + int(got_v != atteso_v)
    print(f"SALTO classifica               errori {err} (comprate {len(got_c)}, vendute {len(got_v)})")
    tot_err += err
    print("TOTALE ERRORI", tot_err)
    sys.exit(1 if tot_err else 0)


if __name__ == "__main__":
    main()
