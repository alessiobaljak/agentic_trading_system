"""Programma 7, prova 171 (CENTONONA.md + «Chiusura delle ambiguita'» del 3 dicembre 2026 + VERIFICA_CENTONONA.md punti 1-21): i supporti e le
resistenze come li usa un trader. Quattro varianti: RB (rimbalzo) e RT (rottura confermata) a 4 ore e a 1 giorno; il controllo a caso (20
estrazioni, seme 20261203, non decide e non conta). Nessun parametro si cerca.

Dati: candele a 1 ora (`esecuzione.ore_di`, unite in barre da 4 ore e da 1 giorno), pannello giornaliero (`seconda.pannello`) per
l'universo mensile, regolamenti veri del funding (`seconda._regolamenti`). Costi e scarti come le altre prove (motore5.scarto, TAKER, MAKER).
Esame: `asticella.esame` (regola in vigore, accanto quella fino al 27 novembre).

Uso: python3 -m research.programma7.centonona
"""
from __future__ import annotations

import json
import math
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast
from research.programma6 import esecuzione as es
from research.programma6 import seconda as sc
from research.src.prove import registra

QUI = Path(__file__).parent
RIS = QUI / "risultati_centonona"
ID = "centonona"
SEME = 20261203
ESTRAZIONI = 20

# parametri fissi scritti nelle regole
LATO = 5            # barre prima e dopo per un massimo/minimo locale
FINESTRA = 250      # barre
N_ATR = 14
LARG_ZONA = 1.0     # x ATR
MIN_PUNTI = 3
DIST_PUNTI = 5      # barre
LONTANO = 8.0       # x ATR
RB_STOP, RT_STOP, RT_ROTTURA = 0.5, 0.25, 0.25
OBIETTIVO_RT = 2.0
RT_STOP_MAX = 4.0
DURATA = 20
MAXPOS = 10
QUOTA = 0.10
TAKER, MAKER = 0.0005, 0.0002
N_MONETE, GIORNI_VOL, STORIA_MIN = 30, 90, 60

GIORNO0 = sc.giorno(2019, 9, 1)       # solo per i livelli: le barre di prima del 2021
GIORNO_FINE = sc.giorno(2026, 11, 1)  # escluso: l'ultima barra e' del 31 ottobre 2026
INIZIO_SEGNALI = sc.giorno(2021, 1, 1)
VARIANTI = {"RB4h": (0, 4), "RB1g": (0, 24), "RT4h": (1, 4), "RT1g": (1, 24)}
NOMI = {"RB4h": "171 RB4h", "RB1g": "171 RB1g", "RT4h": "171 RT4h", "RT1g": "171 RT1g"}
PARAMETRI = {"lato": LATO, "finestra": FINESTRA, "atr": N_ATR, "larghezza_zona_atr": LARG_ZONA, "min_punti": MIN_PUNTI, "dist_punti": DIST_PUNTI,
             "lontano_atr": LONTANO, "rb_stop_atr": RB_STOP, "rt_stop_atr": RT_STOP, "rt_rottura_atr": RT_ROTTURA, "obiettivo_rt": OBIETTIVO_RT,
             "rt_stop_max_atr": RT_STOP_MAX, "durata_barre": DURATA, "tetto": MAXPOS, "quota": QUOTA, "monete": N_MONETE,
             "giorni_volume": GIORNI_VOL, "storia_min": STORIA_MIN, "periodo": "2021-01-01..2026-10-31"}


# ---------------------------------------------------------------------------------------------------------------------------------
# preparazione (python)
# ---------------------------------------------------------------------------------------------------------------------------------

def universo_mensile(pan: dict) -> tuple:
    """Per ogni mese dal 2021-01 al 2026-10: le 30 monete con la MEDIA di quote_volume piu' alta nelle 90 giornate prima del primo del mese,
    almeno 60 giorni di storia, nessun minimo di volume (CENTONONA.md, chiusura del 3 dicembre). Restituisce (U [mesi,S] bool, VOL [mesi,S],
    ammesse per mese)."""
    V, C, t0 = pan["quote_volume"], pan["close"], pan["t0"]
    S = C.shape[1]
    ok = np.isfinite(C)
    primo = np.where(ok.any(axis=0), ok.argmax(axis=0), 10 ** 9)
    mesi = [(a, m) for a in range(2021, 2027) for m in range(1, 13) if (a, m) <= (2026, 10)]
    U = np.zeros((len(mesi), S), bool)
    VOL = np.zeros((len(mesi), S))
    ammesse = []
    for k, (a, m) in enumerate(mesi):
        r0 = sc.giorno(a, m, 1) - t0
        fin = V[r0 - GIORNI_VOL:r0]
        with np.errstate(all="ignore"):
            media = np.nanmean(fin, axis=0)
        ok_m = np.isfinite(media) & ((r0 - primo) >= STORIA_MIN)
        cand = np.flatnonzero(ok_m)
        scelte = cand[np.argsort(-media[cand], kind="stable")][:N_MONETE]
        U[k, scelte] = True
        VOL[k] = np.nan_to_num(media)
        ammesse.append(int(len(cand)))
    return U, VOL, ammesse, mesi


def barre_da_ore(pan: dict, coin_idx: list, log) -> dict:
    """Le candele a 1 ora di ogni moneta messe su una griglia oraria comune (NaN dove manca); poi unite in barre da 4 ore e da 1 giorno
    (una barra esiste solo se ha tutte le sue ore). Restituisce {k: dict di array [T,S]}."""
    h0, nh = GIORNO0 * 24, (GIORNO_FINE - GIORNO0) * 24
    S = len(coin_idx)
    G = {k: np.full((nh, S), np.nan) for k in ("open", "high", "low", "close")}
    ore_mancanti = {}
    for n, j in enumerate(coin_idx):
        s = pan["simboli"][j]
        d = es.ore_di(s)
        if d.empty:
            continue
        r = d.index.to_numpy(np.int64) - h0
        m = (r >= 0) & (r < nh)
        for k in G:
            G[k][r[m], n] = d[k].to_numpy(float)[m]
        ok = np.isfinite(G["close"][:, n]) & np.isfinite(G["open"][:, n]) & np.isfinite(G["high"][:, n]) & np.isfinite(G["low"][:, n])
        pos = np.flatnonzero(ok)
        if len(pos):
            ore_mancanti[s] = int((pos[-1] - pos[0] + 1) - len(pos))
        log(f"[ore] {n + 1}/{S} {s}")
    out = {}
    for k in (4, 24):
        T = nh // k
        O = G["open"].reshape(T, k, S)[:, 0, :]
        C = G["close"].reshape(T, k, S)[:, -1, :]
        H = G["high"].reshape(T, k, S).max(axis=1)
        L = G["low"].reshape(T, k, S).min(axis=1)
        ok = np.isfinite(G["open"]) & np.isfinite(G["high"]) & np.isfinite(G["low"]) & np.isfinite(G["close"])
        ok = ok.reshape(T, k, S).all(axis=1)
        out[k] = {n_: np.where(ok, a, np.nan) for n_, a in (("O", O), ("H", H), ("L", L), ("C", C))}
        out[k]["ok"] = ok
    return out, ore_mancanti


@njit(cache=True)
def _pivot(H, L, PH, PL):
    T, S = H.shape
    ties = np.zeros(2, np.int64)
    for j in range(S):
        for i in range(LATO, T - LATO):
            ok = True
            for k in range(i - LATO, i + LATO + 1):
                if not (H[k, j] == H[k, j] and L[k, j] == L[k, j]):
                    ok = False
                    break
            if not ok:
                continue
            ph, pn, lh, ln = -1e300, -1e300, 1e300, 1e300
            for k in range(i - LATO, i):
                ph = max(ph, H[k, j])
                lh = min(lh, L[k, j])
            for k in range(i + 1, i + LATO + 1):
                pn = max(pn, H[k, j])
                ln = min(ln, L[k, j])
            if H[i, j] > ph and H[i, j] > pn:
                PH[i, j] = True
            elif H[i, j] >= ph and H[i, j] >= pn:
                ties[0] += 1
            if L[i, j] < lh and L[i, j] < ln:
                PL[i, j] = True
            elif L[i, j] <= lh and L[i, j] <= ln:
                ties[1] += 1
    return ties


@njit(cache=True)
def _atr(H, L, C):
    T, S = H.shape
    A = np.full((T, S), np.nan)
    tr = np.full((T, S), np.nan)
    for j in range(S):
        for t in range(1, T):
            if H[t, j] == H[t, j] and L[t, j] == L[t, j] and C[t - 1, j] == C[t - 1, j]:
                tr[t, j] = max(H[t, j] - L[t, j], abs(H[t, j] - C[t - 1, j]), abs(L[t, j] - C[t - 1, j]))
        for t in range(N_ATR, T):
            s = 0.0
            ok = True
            for k in range(t - N_ATR + 1, t + 1):
                if tr[k, j] != tr[k, j]:
                    ok = False
                    break
                s += tr[k, j]
            if ok:
                A[t, j] = s / N_ATR
    return A


# ---------------------------------------------------------------------------------------------------------------------------------
# le zone e il motore (numba)
# ---------------------------------------------------------------------------------------------------------------------------------

@njit(cache=True)
def zone_a(j, t, atr, PH, PL, H, L, ORD, first, zl, zh, zn):
    """Le zone valide (>= 3 punti, punti a 5 barre uno dall'altro) alla chiusura della barra t, con i soli punti noti fino a t.
    Le distanze si contano in barre che esistono (ORD = quante barre esistono fino a quella barra), come scritto al punto 1 della verifica."""
    if not (atr == atr) or atr <= 0:
        return 0
    ot = ORD[t, j]
    n = 0
    pp = np.empty(2 * FINESTRA + 4)
    pi = np.empty(2 * FINESTRA + 4, np.int64)
    i = t
    while i >= first:
        d = ot - ORD[i, j]
        if d > FINESTRA:
            break
        if d >= LATO:
            if PH[i, j] and n < len(pp):
                pp[n] = H[i, j]
                pi[n] = ORD[i, j]
                n += 1
            if PL[i, j] and n < len(pp):
                pp[n] = L[i, j]
                pi[n] = ORD[i, j]
                n += 1
        i -= 1
    if n < MIN_PUNTI:
        return 0
    pp = pp[:n]
    pi = pi[:n]
    ordine = np.argsort(pp)
    nz = 0
    i = 0
    while i < n:
        p0 = pp[ordine[i]]
        k = i
        while k < n and pp[ordine[k]] <= p0 + LARG_ZONA * atr:
            k += 1
        if k - i >= MIN_PUNTI:
            sl = ordine[i:k]
            idx = pi[sl]
            pr = pp[sl]
            o2 = np.argsort(idx)
            ultimo = -1000000
            cnt = 0
            lo, hi = 1e300, -1e300
            for q in o2:
                if idx[q] - ultimo >= DIST_PUNTI:
                    ultimo = idx[q]
                    cnt += 1
                    lo = min(lo, pr[q])
                    hi = max(hi, pr[q])
            if cnt >= MIN_PUNTI and nz < len(zl):
                zl[nz] = lo
                zh[nz] = hi
                zn[nz] = cnt
                nz += 1
        i = k
    return nz


@njit(cache=True)
def _chiudi(j, b, px, px_raw, tipo, fee, P, PI, tr_i, tr_f, cont, pnl_ls):
    s = P[j, 0]
    q = P[j, 3]
    gain = s * q * (px - P[j, 7])
    costo = fee * q * px
    k = 0 if s > 0 else 1
    pnl_ls[b, k] += gain - costo
    P[j, 12] += gain - costo
    P[j, 13] += costo
    P[j, 14] += q * abs(px - px_raw)
    n = cont[0]
    if n < tr_i.shape[0]:
        tr_i[n, 0] = j
        tr_i[n, 1] = int(s)
        tr_i[n, 2] = PI[j, 0]
        tr_i[n, 3] = b
        tr_i[n, 4] = tipo
        tr_i[n, 5] = PI[j, 1]
        tr_f[n, 0] = P[j, 1]
        tr_f[n, 1] = P[j, 2]
        tr_f[n, 2] = px
        tr_f[n, 3] = P[j, 8]
        tr_f[n, 4] = P[j, 9]
        tr_f[n, 5] = P[j, 10]
        tr_f[n, 6] = P[j, 11]
        tr_f[n, 7] = P[j, 12]
        tr_f[n, 8] = q
        tr_f[n, 9] = P[j, 13]
        tr_f[n, 10] = P[j, 14]
    else:
        cont[15] = 1
    cont[0] += 1
    P[j, 0] = 0.0
    PI[j, 3] = b


@njit(cache=True)
def simula(modo, O, H, L, C, ATR, PH, PL, ORD, first, last, U, VOL, mon, bar0, slip,
           rc_bar, rc_j, rc_side, rc_ks, rc_kt, rc_kz, rc_key, tr_i, tr_f, pnl_ls, cont):
    """Il motore barra per barra. modo 0 = RB, 1 = RT, 2 = entrate a caso (candidati in rc_*). Contatori in cont:
    0 operazioni chiuse, 1 saltati per il tetto, 2 saltati perche' l'apertura e' oltre lo stop, 3 saltati per obiettivo troppo vicino,
    4 saltati per stop oltre 4 ATR (RT), 5 candidati validi, 6 candidati prima dei filtri, 7 uscite forzate a fine dati,
    8 entrate a caso bloccate (moneta occupata), 9 entrate, 15 = troppe operazioni per l'array."""
    T, S = O.shape
    P = np.zeros((S, 15))
    PI = np.zeros((S, 4), np.int64)
    PI[:, 3] = -1000
    pend_side = np.zeros(S, np.int64)
    pend_lo = np.zeros(S)
    pend_hi = np.zeros(S)
    pend_n = np.zeros(S)
    pend_bar = np.full(S, -10, np.int64)
    # candidati per la barra dopo
    cj = np.zeros(S + 4096, np.int64)
    cs = np.zeros(S + 4096)
    cstop = np.zeros(S + 4096)
    ctgt = np.zeros(S + 4096)
    clvl = np.zeros(S + 4096)
    catr = np.zeros(S + 4096)
    cn = np.zeros(S + 4096)
    cks = np.zeros(S + 4096)
    ckt = np.zeros(S + 4096)
    ckz = np.zeros(S + 4096)
    nc = 0
    al = np.zeros(64)
    ah = np.zeros(64)
    an = np.zeros(64)
    bl = np.zeros(64)
    bh = np.zeros(64)
    bn = np.zeros(64)
    valido = np.zeros(S + 4096, np.bool_)
    ptr = 0
    nrc = len(rc_bar)
    aperte = 0
    bstart = max(bar0 - 3, 20)
    for b in range(bstart, T):
        # (A) uscite all'apertura (tempo, chiusura oltre il livello, fine dei dati)
        for j in range(S):
            if P[j, 0] == 0.0 or not (O[b, j] == O[b, j]):
                continue
            tipo = 0
            if ORD[b, j] - ORD[PI[j, 0], j] >= DURATA:
                tipo = 2
            elif PI[j, 2] == 1:
                tipo = 3
            elif b >= last[j]:
                tipo = 4
                cont[7] += 1
            if tipo > 0:
                s = P[j, 0]
                px = O[b, j] * (1.0 - s * slip[j])
                _chiudi(j, b, px, O[b, j], tipo, TAKER, P, PI, tr_i, tr_f, cont, pnl_ls)
                aperte -= 1
        # (B) entrate all'apertura
        if modo == 2:
            nc = 0
            while ptr < nrc and rc_bar[ptr] < b:
                ptr += 1
            while ptr < nrc and rc_bar[ptr] == b:
                cj[nc] = rc_j[ptr]
                cs[nc] = rc_side[ptr]
                cks[nc] = rc_ks[ptr]
                ckt[nc] = rc_kt[ptr]
                ckz[nc] = rc_kz[ptr]
                cn[nc] = rc_key[ptr]
                nc += 1
                ptr += 1
        nv = 0
        if b >= bar0:
            for c in range(nc):
                j = cj[c]
                s = cs[c]
                valido[c] = False
                if modo == 2:
                    cont[6] += 1
                if P[j, 0] != 0.0 or PI[j, 3] > b - 2:
                    if modo == 2:
                        cont[8] += 1
                    continue
                if not (O[b, j] == O[b, j]) or b >= last[j]:
                    continue
                pr = O[b, j]
                if modo == 2:
                    atr = ATR[b - 1, j]
                    if not (atr == atr):
                        continue
                    catr[c] = atr
                    cstop[c] = pr - s * cks[c] * atr
                    ctgt[c] = pr + s * ckt[c] * atr
                    clvl[c] = pr - s * ckz[c] * atr if ckz[c] == ckz[c] else np.nan
                else:
                    atr = catr[c]
                ds = s * (pr - cstop[c])
                if modo != 2:
                    if not ds > 0:
                        cont[2] += 1
                        continue
                    if modo == 1 and ds > RT_STOP_MAX * atr:
                        cont[4] += 1
                        continue
                    if not (ctgt[c] == ctgt[c]):
                        ctgt[c] = pr + s * OBIETTIVO_RT * ds
                    else:
                        if s * (ctgt[c] - pr) < ds:
                            cont[3] += 1
                            continue
                    cks[c] = ds / atr
                    ckt[c] = s * (ctgt[c] - pr) / atr
                    ckz[c] = s * (pr - clvl[c]) / atr if clvl[c] == clvl[c] else np.nan
                valido[c] = True
                nv += 1
            cont[5] += nv
            libero = MAXPOS - aperte
            presi = 0
            mm = mon[b]
            while presi < libero and presi < nv:
                best = -1
                for c in range(nc):
                    if not valido[c]:
                        continue
                    if best < 0:
                        best = c
                        continue
                    if cn[c] != cn[best]:
                        if cn[c] > cn[best]:
                            best = c
                        continue
                    vc = VOL[mm, cj[c]] if mm >= 0 else 0.0
                    vb = VOL[mm, cj[best]] if mm >= 0 else 0.0
                    if modo == 2:
                        continue
                    if vc != vb:
                        if vc > vb:
                            best = c
                        continue
                    if cj[c] < cj[best]:
                        best = c
                c = best
                valido[c] = False
                j = cj[c]
                s = cs[c]
                pr = O[b, j]
                pe = pr * (1.0 + s * slip[j])
                q = QUOTA / pe
                P[j, 0] = s
                P[j, 1] = pr
                P[j, 2] = pe
                P[j, 3] = q
                P[j, 4] = cstop[c]
                P[j, 5] = ctgt[c]
                P[j, 6] = clvl[c]
                P[j, 7] = pe
                P[j, 8] = cks[c]
                P[j, 9] = ckt[c]
                P[j, 10] = ckz[c]
                P[j, 11] = catr[c]
                P[j, 12] = -TAKER * q * pe
                P[j, 13] = TAKER * q * pe
                P[j, 14] = q * abs(pe - pr)
                PI[j, 0] = b
                PI[j, 1] = int(cn[c]) if modo != 2 else 0
                PI[j, 2] = 0
                k = 0 if s > 0 else 1
                pnl_ls[b, k] += -TAKER * q * pe
                aperte += 1
                cont[9] += 1
                presi += 1
            cont[1] += nv - presi
        nc = 0
        # (C) dentro la barra: stop e obiettivo, poi marca a mercato e uscita per chiusura
        for j in range(S):
            s = P[j, 0]
            if s == 0.0 or not (O[b, j] == O[b, j]):
                continue
            stop, tgt = P[j, 4], P[j, 5]
            e = PI[j, 0]
            fatto = False
            if s > 0:
                if b > e and O[b, j] <= stop:
                    _chiudi(j, b, O[b, j] * (1.0 - slip[j]), O[b, j], 0, TAKER, P, PI, tr_i, tr_f, cont, pnl_ls)
                    fatto = True
                elif L[b, j] <= stop:
                    _chiudi(j, b, stop * (1.0 - slip[j]), stop, 0, TAKER, P, PI, tr_i, tr_f, cont, pnl_ls)
                    fatto = True
                elif H[b, j] > tgt:
                    _chiudi(j, b, tgt, tgt, 1, MAKER, P, PI, tr_i, tr_f, cont, pnl_ls)
                    fatto = True
            else:
                if b > e and O[b, j] >= stop:
                    _chiudi(j, b, O[b, j] * (1.0 + slip[j]), O[b, j], 0, TAKER, P, PI, tr_i, tr_f, cont, pnl_ls)
                    fatto = True
                elif H[b, j] >= stop:
                    _chiudi(j, b, stop * (1.0 + slip[j]), stop, 0, TAKER, P, PI, tr_i, tr_f, cont, pnl_ls)
                    fatto = True
                elif L[b, j] < tgt:
                    _chiudi(j, b, tgt, tgt, 1, MAKER, P, PI, tr_i, tr_f, cont, pnl_ls)
                    fatto = True
            if fatto:
                aperte -= 1
                continue
            k = 0 if s > 0 else 1
            pnl_ls[b, k] += s * P[j, 3] * (C[b, j] - P[j, 7])
            P[j, 12] += s * P[j, 3] * (C[b, j] - P[j, 7])
            P[j, 7] = C[b, j]
            lvl = P[j, 6]
            if lvl == lvl:
                if (s > 0 and C[b, j] < lvl) or (s < 0 and C[b, j] > lvl):
                    PI[j, 2] = 1
        # (D) alla chiusura: i segnali per la barra dopo (solo RB e RT)
        if modo == 2 or b + 2 >= T:
            continue
        for j in range(S):
            if not (C[b, j] == C[b, j] and C[b - 1, j] == C[b - 1, j] and O[b, j] == O[b, j]):
                continue
            atr = ATR[b, j]
            atr1 = ATR[b - 1, j]
            if not (atr == atr and atr1 == atr1):
                continue
            if modo == 0:
                if b + 1 < bar0 or b + 1 >= last[j]:
                    continue
                m1 = mon[b + 1]
                if m1 < 0 or not U[m1, j]:
                    continue
                if P[j, 0] != 0.0 or PI[j, 3] > b - 1:
                    continue
                na = zone_a(j, b - 1, atr1, PH, PL, H, L, ORD, first[j], al, ah, an)
                if na == 0:
                    continue
                # distanza dalla chiusura a ogni zona (regola 6)
                dmin = 1e300
                for z in range(na):
                    if C[b, j] < al[z]:
                        d = al[z] - C[b, j]
                    elif C[b, j] > ah[z]:
                        d = C[b, j] - ah[z]
                    else:
                        d = 0.0
                    dmin = min(dmin, d)
                if dmin > LONTANO * atr:
                    continue
                bl_ = -1
                bs_ = -1
                for z in range(na):
                    if C[b - 1, j] > ah[z] and L[b, j] <= ah[z] and C[b, j] >= ah[z] and C[b, j] > O[b, j]:
                        if bl_ < 0 or an[z] > an[bl_] or (an[z] == an[bl_] and ah[z] > ah[bl_]):
                            bl_ = z
                    if C[b - 1, j] < al[z] and H[b, j] >= al[z] and C[b, j] <= al[z] and C[b, j] < O[b, j]:
                        if bs_ < 0 or an[z] > an[bs_] or (an[z] == an[bs_] and al[z] < al[bs_]):
                            bs_ = z
                if bl_ < 0 and bs_ < 0:
                    continue
                if bl_ >= 0 and bs_ >= 0:
                    lungo = an[bl_] >= an[bs_]
                else:
                    lungo = bl_ >= 0
                nb = zone_a(j, b, atr, PH, PL, H, L, ORD, first[j], bl, bh, bn)
                c = nc
                cj[c] = j
                catr[c] = atr
                clvl[c] = np.nan
                if lungo:
                    z = bl_
                    cs[c] = 1.0
                    cstop[c] = al[z] - RB_STOP * atr
                    t_ = np.nan
                    for y in range(nb):
                        if bl[y] > C[b, j] and (t_ != t_ or bl[y] < t_):
                            t_ = bl[y]
                    ctgt[c] = t_
                    cn[c] = an[z]
                else:
                    z = bs_
                    cs[c] = -1.0
                    cstop[c] = ah[z] + RB_STOP * atr
                    t_ = np.nan
                    for y in range(nb):
                        if bh[y] < C[b, j] and (t_ != t_ or bh[y] > t_):
                            t_ = bh[y]
                    ctgt[c] = t_
                    cn[c] = an[z]
                nc += 1
                cont[6] += 1
            else:
                # RT: prima la conferma della rottura di ieri, poi la rottura di oggi
                if pend_bar[j] == b - 1 and pend_side[j] != 0:
                    s = float(pend_side[j])
                    lo, hi = pend_lo[j], pend_hi[j]
                    ok = False
                    if s > 0:
                        ok = C[b, j] > hi and L[b, j] >= lo
                    else:
                        ok = C[b, j] < lo and H[b, j] <= hi
                    pend_side[j] = 0
                    if ok and b + 1 >= bar0 and b + 1 < last[j] and P[j, 0] == 0.0 and PI[j, 3] <= b - 1:
                        m1 = mon[b + 1]
                        if m1 >= 0 and U[m1, j]:
                            c = nc
                            cj[c] = j
                            cs[c] = s
                            catr[c] = atr
                            cn[c] = pend_n[j]
                            ctgt[c] = np.nan
                            if s > 0:
                                cstop[c] = lo - RT_STOP * atr
                                clvl[c] = hi
                            else:
                                cstop[c] = hi + RT_STOP * atr
                                clvl[c] = lo
                            nc += 1
                            cont[6] += 1
                # rottura di oggi (ordine alla barra b+2)
                if b + 2 >= last[j]:
                    continue
                m2 = mon[b + 2] if b + 2 < T else -1
                if m2 < 0 or not U[m2, j]:
                    continue
                na = zone_a(j, b - 1, atr1, PH, PL, H, L, ORD, first[j], al, ah, an)
                if na == 0:
                    continue
                bl_ = -1
                bs_ = -1
                for z in range(na):
                    if C[b - 1, j] < al[z] and C[b, j] > ah[z] + RT_ROTTURA * atr:
                        if bl_ < 0 or an[z] > an[bl_] or (an[z] == an[bl_] and ah[z] > ah[bl_]):
                            bl_ = z
                    if C[b - 1, j] > ah[z] and C[b, j] < al[z] - RT_ROTTURA * atr:
                        if bs_ < 0 or an[z] > an[bs_] or (an[z] == an[bs_] and al[z] < al[bs_]):
                            bs_ = z
                if bl_ < 0 and bs_ < 0:
                    continue
                if bl_ >= 0 and bs_ >= 0:
                    lungo = an[bl_] >= an[bs_]
                else:
                    lungo = bl_ >= 0
                z = bl_ if lungo else bs_
                pend_side[j] = 1 if lungo else -1
                pend_lo[j] = al[z]
                pend_hi[j] = ah[z]
                pend_n[j] = an[z]
                pend_bar[j] = b
    return aperte


@njit(cache=True)
def _funding(ts, tasso, ent, usc, side, t0ms, durms, fb, out):
    """Per ogni operazione la somma dei regolamenti con ent < ts <= usc; il regolamento va alla barra che finisce a quell'istante."""
    for n in range(len(ent)):
        a = np.searchsorted(ts, ent[n], side="right")
        b = np.searchsorted(ts, usc[n], side="right")
        tot = 0.0
        for k in range(a, b):
            f = -side[n] * tasso[k] * QUOTA
            tot += f
            bar = (ts[k] - 1 - t0ms) // durms
            col = 0 if side[n] > 0 else 1
            fb[bar, col] += f
        out[n] = tot


# ---------------------------------------------------------------------------------------------------------------------------------
# il conto di una variante
# ---------------------------------------------------------------------------------------------------------------------------------

def regolamenti(pan: dict, coin_idx: list) -> dict:
    out = {}
    for n, j in enumerate(coin_idx):
        s = pan["simboli"][j]
        base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
        arch, nuovi, _, _ = sc._regolamenti(base)
        d = pd.concat([arch, nuovi], ignore_index=True).drop_duplicates("ts").sort_values("ts")
        giorno = d["ts"].to_numpy(np.int64) // 86_400_000
        m = np.ones(len(d), bool)
        if dal is not None:
            m &= giorno >= dal
        if al is not None:
            m &= giorno < al
        d = d[m]
        out[n] = (d["ts"].to_numpy(np.int64), d["tasso"].to_numpy(float))
    return out


def conto(modo, k, D, ctx, rc=None):
    """Esegue il motore e aggiunge il funding. Restituisce (trades DataFrame, pnl per barra [T,2] netto di funding, contatori)."""
    O, H, L, C, A, PH, PL = D["O"], D["H"], D["L"], D["C"], D["ATR"], D["PH"], D["PL"]
    T, S = O.shape
    N = 400_000
    tr_i = np.zeros((N, 6), np.int64)
    tr_f = np.zeros((N, 11))
    pnl_ls = np.zeros((T, 2))
    cont = np.zeros(16, np.int64)
    if rc is None:
        rc = (np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0))
    simula(modo, O, H, L, C, A, PH, PL, D["ORD"], D["first"], D["last"], ctx["U"], ctx["VOL"], ctx["mon"], D["bar0"], ctx["slip"],
           rc[0], rc[1], rc[2], rc[3], rc[4], rc[5], rc[6], tr_i, tr_f, pnl_ls, cont)
    if cont[15]:
        raise RuntimeError("troppe operazioni per l'array (400000)")
    n = int(cont[0])
    tr = pd.DataFrame(tr_i[:n], columns=["j", "side", "e", "x", "tipo", "npts"])
    f = pd.DataFrame(tr_f[:n], columns=["pe_raw", "pe", "px", "ks", "kt", "kz", "atr", "pnl_prezzo_costi", "q", "fee", "scarto"])
    tr = pd.concat([tr, f], axis=1)
    # funding vero
    durms = k * 3_600_000
    t0ms = GIORNO0 * 24 * 3_600_000
    fb = np.zeros((T, 2))
    tr["funding"] = 0.0
    tr["senza_funding"] = False
    for j, g in tr.groupby("j"):
        ts, tasso = ctx["reg"][j]
        if len(ts) == 0:
            tr.loc[g.index, "senza_funding"] = True
            continue
        ent = t0ms + g["e"].to_numpy(np.int64) * durms
        # uscita all'apertura (tempo, chiusura, fine dati): all'inizio della barra x; dentro la barra (stop, obiettivo): fino alla fine della barra
        inizio_x = t0ms + g["x"].to_numpy(np.int64) * durms
        usc = np.where(g["tipo"].to_numpy() <= 1, inizio_x + durms - 1, inizio_x)
        out = np.zeros(len(g))
        _funding(ts, tasso, ent, usc, g["side"].to_numpy(float), t0ms, durms, fb, out)
        tr.loc[g.index, "funding"] = out
        tr.loc[g.index, "senza_funding"] = usc.max() > ts.max() + 8 * 3_600_000
    tr["netto"] = tr["pnl_prezzo_costi"] + tr["funding"]
    return tr, pnl_ls + fb, cont, fb


def serie(pnl_bar: np.ndarray, k: int) -> tuple:
    """Giorno per giorno e settimana per settimana (lunedi' 00:00 UTC) dalla somma delle barre."""
    T = pnl_bar.shape[0]
    giorno = GIORNO0 + (np.arange(T) * k) // 24
    g = pd.Series(pnl_bar.sum(axis=1), index=giorno).groupby(level=0).sum()
    g = g[(g.index >= INIZIO_SEGNALI) & (g.index < GIORNO_FINE)]
    lun = ((g.index.to_numpy() + 3) // 7) * 7 - 3
    w = g.groupby(lun).sum()
    w = w[(w.index >= sc.giorno(2021, 1, 4)) & (w.index + 6 < GIORNO_FINE)]       # solo settimane intere
    return g, w


def sharpe_sett(w: pd.Series) -> float:
    sd = w.std(ddof=1)
    return float(w.mean() / sd * math.sqrt(52)) if len(w) > 2 and sd > 0 else 0.0


def per_anno_somma(g: pd.Series) -> dict:
    anni = pd.to_datetime(g.index.to_numpy() * 86400, unit="s").year
    return {int(a): float(v) for a, v in g.groupby(anni).sum().items()}


def descrizione(tr: pd.DataFrame, g: pd.Series, w: pd.Series, cont, k: int, anni_tot: float) -> dict:
    n = len(tr)
    pos = tr["netto"] > 0
    giorni = len(g)
    dur_barre = (tr["x"] - tr["e"]).to_numpy()
    d = {"operazioni": n, "operazioni_al_giorno": n / giorni if giorni else 0.0, "durata_media_ore": float(dur_barre.mean() * k) if n else 0.0,
         "quota_vincenti": float(pos.mean()) if n else 0.0,
         "vincita_media_su_valore": float((tr.loc[pos, "netto"] / QUOTA).mean()) if pos.any() else 0.0,
         "perdita_media_su_valore": float((tr.loc[~pos, "netto"] / QUOTA).mean()) if (~pos).any() else 0.0,
         "commissioni_e_scarto_medi_su_valore": float(((tr["fee"] + tr["scarto"]) / QUOTA).mean()) if n else 0.0,
         "commissioni_annue": float(tr["fee"].sum() / anni_tot), "scarto_annuo": float(tr["scarto"].sum() / anni_tot),
         "funding_annuo": float(tr["funding"].sum() / anni_tot), "prezzo_annuo_lordo_dei_costi": float((tr["pnl_prezzo_costi"] + tr["fee"]).sum() / anni_tot),
         "rendimento_annuo": float(g.sum() / anni_tot), "per_anno_somma": per_anno_somma(g),
         "sharpe_52": sharpe_sett(w), "settimane": int(len(w)),
         "sharpe_365_giorni": float(g.mean() / g.std(ddof=1) * math.sqrt(365)) if g.std(ddof=1) > 0 else 0.0,
         "discesa_max_somma": float((np.cumsum(g.to_numpy()) - np.maximum.accumulate(np.cumsum(g.to_numpy()))).min()),
         "tipi_uscita": {n_: int((tr["tipo"] == i).sum()) for i, n_ in enumerate(["stop", "obiettivo", "tempo", "chiusura", "fine_dati"])},
         "candidati_prima_dei_filtri": int(cont[6]), "candidati_validi": int(cont[5]), "entrati": int(cont[9]),
         "saltati_per_il_tetto": int(cont[1]), "saltati_apertura_oltre_lo_stop": int(cont[2]), "saltati_obiettivo_vicino": int(cont[3]),
         "saltati_stop_oltre_4_ATR": int(cont[4]), "uscite_forzate_fine_dati": int(cont[7]), "entrate_a_caso_bloccate": int(cont[8]),
         "operazioni_senza_funding": int(tr["senza_funding"].sum())}
    d["quota_saltati_tetto"] = d["saltati_per_il_tetto"] / max(1, d["saltati_per_il_tetto"] + d["entrati"])
    for lato, nome in ((1, "lunghi"), (-1, "corti")):
        t = tr[tr["side"] == lato]
        d[nome] = {"operazioni": int(len(t)), "quota_vincenti": float((t["netto"] > 0).mean()) if len(t) else 0.0,
                   "netto_annuo": float(t["netto"].sum() / anni_tot)}
    return d


def estrazioni_a_caso(tr: pd.DataFrame, D: dict, ctx: dict, k: int, rng: np.random.Generator):
    """Una estrazione: per ogni (moneta, mese) lo stesso numero di operazioni vere, barre a caso (senza ripetere), stesso verso, stessi stop e
    obiettivo in ATR, stessa uscita per chiusura (RT)."""
    mon = ctx["mon"]
    e_mese = mon[tr["e"].to_numpy()]
    gruppi = tr.assign(m=e_mese).groupby(["j", "m"])
    bars, js, sides, kss, kts, kzs, keys = [], [], [], [], [], [], []
    for (j, m), g in gruppi:
        elig = ctx["eleggibili"][(j, m)] if (j, m) in ctx["eleggibili"] else ctx["eleggibili"].setdefault((j, m), _eleggibili(D, ctx, j, m))
        n = min(len(g), len(elig))
        if n == 0:
            continue
        sc_ = rng.choice(elig, size=n, replace=False)
        pick = rng.permutation(len(g))[:n]
        bars += list(sc_)
        js += [j] * n
        sides += list(g["side"].to_numpy()[pick])
        kss += list(g["ks"].to_numpy()[pick])
        kts += list(g["kt"].to_numpy()[pick])
        kzs += list(g["kz"].to_numpy()[pick])
        keys += list(rng.random(n))
    o = np.argsort(np.array(bars, np.int64), kind="stable")
    arr = lambda x, t=float: np.array(x, t)[o]      # noqa: E731
    return (arr(bars, np.int64), arr(js, np.int64), arr(sides), arr(kss), arr(kts), arr(kzs), arr(keys))


def _eleggibili(D, ctx, j, m):
    mon = ctx["mon"]
    b = np.flatnonzero(mon == m)
    ok = np.isfinite(D["O"][b, j]) & np.isfinite(D["ATR"][b - 1, j]) & (b < D["last"][j]) & (b >= D["bar0"])
    return b[ok]


# ---------------------------------------------------------------------------------------------------------------------------------
# esecuzione
# ---------------------------------------------------------------------------------------------------------------------------------

def prepara(log=print) -> tuple:
    pan = sc.pannello()
    U, VOL, ammesse, mesi = universo_mensile(pan)
    coin_idx = sorted(set(np.flatnonzero(U.any(axis=0)).tolist()))
    log(f"[171] monete nell'universo di almeno un mese: {len(coin_idx)}; mesi con meno di 30 ammesse: "
        f"{[(f'{a}-{m:02d}', n) for (a, m), n in zip(mesi, ammesse) if n < N_MONETE]}")
    Uc, Vc = U[:, coin_idx], VOL[:, coin_idx]
    barre, ore_mancanti = barre_da_ore(pan, coin_idx, lambda x: None)
    reg = regolamenti(pan, coin_idx)
    slip = np.array([m5.scarto(pan["simboli"][j]) for j in coin_idx])
    info = {"monete": len(coin_idx), "monete_per_mese_ammesse_minimo": int(min(ammesse)), "mesi_sotto_30": [f"{a}-{m:02d}:{n}" for (a, m), n in zip(mesi, ammesse) if n < N_MONETE],
            "ore_mancanti_dentro_la_vita": {s: n for s, n in ore_mancanti.items() if n}, "funding_senza_regolamenti": [pan["simboli"][j] for n, j in enumerate(coin_idx) if len(reg[n][0]) == 0]}
    return pan, coin_idx, Uc, Vc, barre, reg, slip, info, mesi


def dati_scala(barre: dict, k: int, mesi: list) -> tuple:
    B = barre[k]
    O, H, L, C = B["O"], B["H"], B["L"], B["C"]
    T, S = O.shape
    PH = np.zeros((T, S), np.bool_)
    PL = np.zeros((T, S), np.bool_)
    A = np.full((T, S), np.nan)
    ok = np.isfinite(C)
    ORD = np.cumsum(ok, axis=0).astype(np.int64)
    ties = np.zeros(2, np.int64)
    for j in range(S):                       # livelli e ATR sulle barre che esistono (buchi saltati), poi rimessi al loro posto
        idx = np.flatnonzero(ok[:, j])
        if len(idx) < 2 * LATO + 2:
            continue
        ph = np.zeros((len(idx), 1), np.bool_)
        pl = np.zeros((len(idx), 1), np.bool_)
        ties += _pivot(H[idx, j][:, None].copy(), L[idx, j][:, None].copy(), ph, pl)
        PH[idx, j] = ph[:, 0]
        PL[idx, j] = pl[:, 0]
        A[idx, j] = _atr(H[idx, j][:, None].copy(), L[idx, j][:, None].copy(), C[idx, j][:, None].copy())[:, 0]
    first = np.where(ok.any(axis=0), ok.argmax(axis=0), T).astype(np.int64)
    last = np.where(ok.any(axis=0), T - 1 - ok[::-1].argmax(axis=0), -1).astype(np.int64)
    buchi = {int(j): int((last[j] - first[j] + 1) - ok[:, j].sum()) for j in range(S) if last[j] >= first[j] and (last[j] - first[j] + 1) != ok[:, j].sum()}
    bar0 = int((INIZIO_SEGNALI - GIORNO0) * 24 // k)
    giorno_barra = GIORNO0 + (np.arange(T) * k) // 24
    dt = pd.to_datetime(giorno_barra * 86400, unit="s")
    mon = ((dt.year - 2021) * 12 + dt.month - 1).to_numpy().astype(np.int64)
    mon = np.where((mon >= 0) & (mon < len(mesi)), mon, -1)
    D = {"O": O, "H": H, "L": L, "C": C, "ATR": A, "PH": PH, "PL": PL, "ORD": ORD, "first": first, "last": last, "bar0": bar0}
    return D, mon, {"punti_scartati_per_uguaglianza_massimi": int(ties[0]), "punti_scartati_per_uguaglianza_minimi": int(ties[1]),
                    "massimi_locali": int(PH.sum()), "minimi_locali": int(PL.sum()), "barre_piatte_high_uguale_low": int(((H == L) & ok).sum()), "buchi_dentro_la_vita": buchi}


def esegui(log=print) -> dict:
    RIS.mkdir(exist_ok=True)
    t_ini = pd.Timestamp.now()
    pan, coin_idx, Uc, Vc, barre, reg, slip, info, mesi = prepara(log)
    log(f"[171] dati pronti ({(pd.Timestamp.now() - t_ini).seconds} s)")
    out = {"info": info, "varianti": {}}
    serie_sett, risultati = {}, {}
    anni_tot = (GIORNO_FINE - INIZIO_SEGNALI) / 365.25
    for nome, (modo, k) in VARIANTI.items():
        try:
            D, mon, dati_info = dati_scala(barre, k, mesi)
            ctx = {"U": Uc, "VOL": Vc, "mon": mon, "slip": slip, "reg": reg, "eleggibili": {}}
            tr, pnl, cont, fb = conto(modo, k, D, ctx)
            g, w = serie(pnl, k)
            d = descrizione(tr, g, w, cont, k, anni_tot)
            d["dati"] = dati_info
            tr.assign(simbolo=[pan["simboli"][coin_idx[j]] for j in tr["j"]]).to_csv(RIS / f"operazioni_{nome}.csv.gz", index=False)
            g.to_csv(RIS / f"giorni_{nome}.csv.gz", header=["netto"])
            w.to_csv(RIS / f"settimane_{nome}.csv.gz", header=["netto"])
            # il controllo a caso
            rng = np.random.default_rng(SEME)
            caso = []
            if len(tr):
                for e_ in range(ESTRAZIONI):
                    rc = estrazioni_a_caso(tr, D, ctx, k, rng)
                    tr_c, pnl_c, cont_c, _ = conto(2, k, D, ctx, rc)
                    gc, wc = serie(pnl_c, k)
                    anni_c = per_anno_somma(gc)
                    caso.append({"operazioni": int(len(tr_c)), "bloccate": int(cont_c[8]), "saltate_tetto": int(cont_c[1]),
                                 "rendimento_annuo": float(gc.sum() / anni_tot), "sharpe_52": sharpe_sett(wc),
                                 "anni_positivi": int(sum(v > 0 for v in anni_c.values())), "quota_vincenti": float((tr_c["netto"] > 0).mean()) if len(tr_c) else 0.0,
                                 "prezzo_costi_annuo": float(tr_c["pnl_prezzo_costi"].sum() / anni_tot) if len(tr_c) else 0.0})
            cc = pd.DataFrame(caso)
            d["a_caso"] = {"estrazioni": cc.to_dict("records"),
                           "riassunto": {c: {"media": float(cc[c].mean()), "min": float(cc[c].min()), "max": float(cc[c].max())} for c in cc.columns} if len(cc) else {},
                           "estrazioni_con_rendimento_sopra_il_vero": int((cc["rendimento_annuo"] > d["rendimento_annuo"]).sum()) if len(cc) else 0}
            serie_sett[NOMI[nome]] = w
            risultati[nome] = d
            log(f"[171] {nome}: {d['operazioni']} operazioni, annuo {100 * d['rendimento_annuo']:+.2f}%, Sharpe {d['sharpe_52']:.2f}, tetto {d['saltati_per_il_tetto']}")
        except Exception:  # noqa: BLE001
            err = traceback.format_exc()
            out["varianti"][nome] = {"errore": err}
            registra(ID, nome, {**PARAMETRI, "variante": nome, "modo": "RB" if modo == 0 else "RT", "barra_ore": k}, f"barre da {k} ore", 0, {},
                     "ERRORE", note=err[-400:], seme=SEME)
            log(f"[171] {nome}: ERRORE {err[-300:]}")
    if serie_sett:
        ex = ast.esame(serie_sett, list(serie_sett))
        out["esame_comune"] = {"in_vigore": {k_: v for k_, v in ex["in_vigore"].items() if k_ not in ("v",)},
                               "non_ufficiali": {"regola_fino_al_27_novembre": {k_: v for k_, v in ex["non_ufficiali"]["regola_fino_al_27_novembre"].items() if k_ != "v"}}}
        for nome, d in risultati.items():
            c = ex["candidate"][NOMI[nome]]
            d["esame"] = {"in_vigore": c["in_vigore"], "regola_fino_al_27_novembre": c["non_ufficiali"]["regola_fino_al_27_novembre"],
                          "gruppo": c["gruppo"], "misure_serie_esame": c["misure"], "controllo_13_ritardi": c["non_ufficiali"].get("controllo_13_ritardi")}
            iv = c["in_vigore"]
            kk = VARIANTI[nome][1]
            registra(ID, nome, {**PARAMETRI, "variante": nome, "modo": "RB" if VARIANTI[nome][0] == 0 else "RT", "barra_ore": kk},
                     f"barre da {kk} ore; settimanale (somma dei giorni)", d["operazioni"],
                     {"annuo": round(d["rendimento_annuo"], 4), "sharpe_52": round(d["sharpe_52"], 4), "quota_vincenti": round(d["quota_vincenti"], 4),
                      "t_robusto": round(iv["t"], 3), "settimane_efficaci": iv["settimane_efficaci"], "probabilita_in_vigore": round(iv["probabilita"], 4),
                      "probabilita_fino_al_27_nov": round(c["non_ufficiali"]["regola_fino_al_27_novembre"]["probabilita"], 4),
                      "saltati_tetto": d["saltati_per_il_tetto"], "caso_annuo_medio": round(d["a_caso"]["riassunto"].get("rendimento_annuo", {}).get("media", float("nan")), 4)},
                     iv["esito"], note="esame in vigore (asticella.esame); a caso: 20 estrazioni, non conta; codice non committato; ESECUZIONE 2 dello stesso codice di regole: corretto un errore di implementazione (posizioni aperte su barre mancanti davano NaN, e livelli/ATR/durata ora contano le barre che esistono); le 4 righe della prima esecuzione sono della versione con l errore e non valgono", seme=SEME)
            out["varianti"][nome] = d
            # i numeri propri (non ufficiali) vanno accanto
    (RIS / "esame.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = esegui(log=lambda x: print(x[:300], flush=True))
    for nome, d in o["varianti"].items():
        if "errore" in d:
            continue
        iv = d["esame"]["in_vigore"]
        print(f"{nome}: ops {d['operazioni']} vinc {100 * d['quota_vincenti']:.0f}% annuo {100 * d['rendimento_annuo']:+.2f}% Sharpe {d['sharpe_52']:.2f} "
              f"t rob {iv['t']:.2f} prob {iv['probabilita']:.2f} -> {iv['esito'][:90]}", flush=True)
    print("CENTONONA FINITA", flush=True)
