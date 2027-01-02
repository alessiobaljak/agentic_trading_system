"""Prova 066: il motore minuto per minuto (forex/ricerca/prova_066/REGOLE.md e AMBIGUITA.md), tutte le coppie insieme.
I prezzi sono di vendita. s = differenza del minuto. Lo stato (eventi, pezzi) passa da un anno all'altro."""
import math
import numpy as np
from numba import njit

SOGLIE = np.array([0.0025, 0.005, 0.01, 0.015])
OMEGA = 2.525729
_p = math.exp(-OMEGA)
S_CAMBIO, S_OLTRE = -math.log(1 - _p), OMEGA
H1 = -(1 - _p) * math.log(1 - _p) - _p * math.log(_p)
H2 = _p * math.log(_p) ** 2 + (1 - _p) * math.log(1 - _p) ** 2 - H1 ** 2
CONTO, UNITA, LEVA = 10000.0, 20.0, 5.0
# colonne dei totali per versione e coppia
REAL, SPREAD, TASSO, MARG, PAGATI, INCASSATI, LIRA, APERTI, CHIUSI, SALTATI, SCARTO, CHIUSI_FINE = range(12)
NTOT = 12


def stato(nc, npa, ng, pool=1_500_000, ncur=24):
    """nc versioni, npa coppie, ng gruppi al massimo."""
    nop = 8
    st = dict(
        modo=np.zeros((nc, npa, nop), np.int64), est=np.zeros((nc, npa, nop)), rif=np.zeros((nc, npa, nop)), inv=np.zeros((nc, npa, nop)),
        testa=np.full((nc, npa, nop), -1, np.int64),
        pP=np.zeros(pool), pq=np.zeros(pool), pQ=np.zeros(pool), pt=np.zeros(pool, np.int64), pdop=np.arange(1, pool + 1), libero=np.zeros(1, np.int64),
        nL=np.zeros((nc, npa)), nS=np.zeros((nc, npa)), K=np.zeros((nc, npa)),
        tot=np.zeros((nc, npa, NTOT)), val=np.zeros((nc, npa)), seg=np.zeros((nc, npa)), pv=np.zeros((nc, npa)),
        G=np.zeros((nc, ng)), expo=np.zeros((nc, ng)), G0=np.full((nc, ng), CONTO), peggio=np.zeros((nc, ng)), levamax=np.zeros((nc, ng)),
        npz=np.zeros((nc, ng), np.int64), npzmax=np.zeros((nc, ng), np.int64), valmax=np.zeros((nc, ncur)), valnet=np.zeros((nc, ncur)),
        ultc=np.full(npa, np.nan), ults=np.zeros(npa), ultu=np.ones(npa),
        Lm=np.zeros((npa, 4), np.int64), Le=np.zeros((npa, 4)), Lr=np.zeros((npa, 4)), Lbuf=np.zeros((npa, 4, 50)), Ln=np.zeros((npa, 4), np.int64),
        Lf=np.ones((npa, 4)))
    return st


@njit(cache=False)
def soglie_storte(d, I, lato, storto):
    """lato 0 compratore, 1 venditore. Ritorna (d al rialzo, d al ribasso, quota)."""
    if not storto or I < 15 - 1e-9:
        return d, d, 1.0
    if I < 30 - 1e-9:
        vicino, lontano, q = 0.75 * d, 1.5 * d, 0.5
    else:
        vicino, lontano, q = 0.5 * d, 2.0 * d, 0.25
    if lato == 0:
        return lontano, vicino, q
    return vicino, lontano, q


@njit(cache=False)
def motore(o, h, l, c, s, uq, comprabile, operare, fine_giorno, ultimo, rL, mg, notti, tm,
           cfg_soglie, cfg_storto, cfg_ind, cfg_molt, cfg_log, gruppo, base, quota, lira, scarto,
           modo, est, rif, inv, testa, pP, pq, pQ, pt, pdop, libero, nL, nS, K, tot, val, seg, pv, G, expo, G0, peggio, levamax,
           npz, npzmax, valmax, valnet, ultc, ults, ultu, Lm, Le, Lr, Lbuf, Ln, Lf,
           diag, conto_g, coppia_g, peggio_g, log, nlog, S_CAMBIO, S_OLTRE, H1, H2, SOGLIE, OMEGA):
    nt, npa = o.shape
    nc = modo.shape[0]
    ng = G.shape[1]
    ncur = valmax.shape[1]
    for i in range(nt):
        for p in range(npa):
            cc = c[i, p]
            if np.isnan(cc):
                continue
            oo, hh, ll, u = o[i, p], h[i, p], l[i, p], uq[i, p]
            primo = np.isnan(ultc[p])
            if primo:
                for k in range(4):
                    Lm[p, k] = 1; Le[p, k] = cc; Lr[p, k] = cc
                    for v in range(nc):
                        for z in (2 * k, 2 * k + 1):
                            modo[v, p, z] = 1; est[v, p, z] = cc; rif[v, p, z] = cc
            ultc[p] = cc; ults[p] = s[i, p]; ultu[p] = u
            bassoprima = cc >= oo
            for v in range(nc):
                g = gruppo[v, p]
                if g < 0:
                    continue
                sp = s[i, p] * cfg_molt[v]
                E = CONTO + G[v, g]
                for k in range(4):
                    if not cfg_soglie[v, k]:
                        continue
                    for lato in range(2):
                        z = 2 * k + lato
                        du, dd, quo = soglie_storte(SOGLIE[k], inv[v, p, z], lato, cfg_storto[v])
                        m = modo[v, p, z]
                        if m == 1:
                            Lu = rif[v, p, z] * (1 + du); Ld = est[v, p, z] * (1 - dd)
                        else:
                            Lu = est[v, p, z] * (1 + du); Ld = rif[v, p, z] * (1 - dd)
                        compra_ok = operare[i] and comprabile[i] and ll * (1 + sp) <= Ld * (1 - sp)
                        vende_ok = operare[i] and hh >= Lu * (1 + sp)
                        apre = compra_ok if lato == 0 else vende_ok
                        chiude = vende_ok if lato == 0 else compra_ok
                        q = 0.0; Q = 0.0; Pa = Ld if lato == 0 else Lu
                        if apre:
                            q = quo * (Lf[p, k] if cfg_ind[v] else 1.0)
                            Q = UNITA * q / (Pa * u)
                            netto = nL[v, p] - nS[v, p]
                            nuovo = netto + Q if lato == 0 else netto - Q
                            vn = abs(nuovo) * Pa * u
                            if abs(nuovo) > abs(netto) and expo[v, g] - val[v, p] + vn > LEVA * E:
                                apre = False
                                tot[v, p, SALTATI] += 1
                        if chiude and testa[v, p, z] >= 0:
                            Px = Lu if lato == 0 else Ld
                            prima = -1
                            j = testa[v, p, z]
                            while j >= 0:
                                dopo = pdop[j]
                                P = pP[j]
                                if (lato == 0 and P * (1 + du) <= Px * (1 + 1e-9)) or (lato == 1 and P * (1 - dd) >= Px * (1 - 1e-9)):
                                    Qj = pQ[j]
                                    if lato == 0:
                                        gua = Qj * (Px - P) * u; nL[v, p] -= Qj; K[v, p] -= Qj * P
                                    else:
                                        gua = Qj * (P - Px) * u; nS[v, p] -= Qj; K[v, p] += Qj * P
                                        tot[v, p, SPREAD] += Qj * Px * sp / (1 + sp) * u
                                    tot[v, p, REAL] += gua
                                    tot[v, p, CHIUSI] += 1
                                    salto = (oo - Px) if lato == 0 else (Px - oo * (1 + sp))
                                    if salto > 0:
                                        diag[v, 4] += 1; diag[v, 5] += Qj * salto * u
                                    npz[v, g] -= 1
                                    inv[v, p, z] -= pq[j]
                                    if cfg_log[v]:
                                        n = nlog[0]
                                        log[n, 0] = pt[j]; log[n, 1] = tm[i]; log[n, 2] = p; log[n, 3] = lato; log[n, 4] = k
                                        log[n, 5] = pq[j]; log[n, 6] = gua / CONTO; log[n, 7] = P; log[n, 8] = Px; log[n, 9] = Qj
                                        nlog[0] = n + 1
                                    if prima < 0:
                                        testa[v, p, z] = dopo
                                    else:
                                        pdop[prima] = dopo
                                    pdop[j] = libero[0]; libero[0] = j
                                else:
                                    prima = j
                                j = dopo
                            if testa[v, p, z] < 0:
                                inv[v, p, z] = 0.0
                        if apre:
                            j = libero[0]
                            if j >= pP.shape[0]:
                                raise ValueError("posti per i pezzi finiti")
                            libero[0] = pdop[j]
                            pP[j] = Pa; pq[j] = q; pQ[j] = Q; pt[j] = tm[i]
                            pdop[j] = testa[v, p, z]; testa[v, p, z] = j
                            inv[v, p, z] += q
                            prima_di = abs(nL[v, p] - nS[v, p])
                            if lato == 0:
                                nL[v, p] += Q; K[v, p] += Q * Pa
                                tot[v, p, SPREAD] += Q * Pa * sp / (1 + sp) * u
                            else:
                                nS[v, p] += Q; K[v, p] -= Q * Pa
                            tot[v, p, APERTI] += 1
                            salto = (Pa - oo * (1 + sp)) if lato == 0 else (oo - Pa)
                            if salto > 0:
                                diag[v, 2] += 1; diag[v, 3] += Q * salto * u
                            npz[v, g] += 1
                            # il valore della coppia si aggiorna subito, per il limite di leva delle aperture dello stesso minuto
                            vn = abs(nL[v, p] - nS[v, p]) * Pa * u
                            expo[v, g] += vn - val[v, p]; val[v, p] = vn
                            if abs(nL[v, p] - nS[v, p]) > prima_di and expo[v, g] / E > diag[v, 0]:
                                diag[v, 0] = expo[v, g] / E
                        # stato: al massimo un evento per verso
                        for leg in range(2):
                            giu = (leg == 0) == bassoprima
                            m = modo[v, p, z]
                            if giu:
                                Ld = (est[v, p, z] if m == 1 else rif[v, p, z]) * (1 - dd)
                                if ll <= Ld:
                                    if m == 1:
                                        modo[v, p, z] = -1; est[v, p, z] = ll; rif[v, p, z] = Ld
                                    else:
                                        rif[v, p, z] = Ld; est[v, p, z] = min(est[v, p, z], ll)
                                elif m == -1:
                                    est[v, p, z] = min(est[v, p, z], ll)
                            else:
                                Lu = (rif[v, p, z] if m == 1 else est[v, p, z]) * (1 + du)
                                if hh >= Lu:
                                    if m == -1:
                                        modo[v, p, z] = 1; est[v, p, z] = hh; rif[v, p, z] = Lu
                                    else:
                                        rif[v, p, z] = Lu; est[v, p, z] = max(est[v, p, z], hh)
                                elif m == 1:
                                    est[v, p, z] = max(est[v, p, z], hh)
                # valore della coppia a fine minuto
                netto = nL[v, p] - nS[v, p]
                vn = abs(netto) * cc * u
                expo[v, g] += vn - val[v, p]; val[v, p] = vn
                nv = tot[v, p, REAL] + u * (netto * cc - K[v, p] - nS[v, p] * cc * sp) + tot[v, p, TASSO] + tot[v, p, MARG]
                G[v, g] += nv - pv[v, p]; pv[v, p] = nv
                sv = netto * cc * u
                valnet[v, base[p]] += sv - seg[v, p]; valnet[v, quota[p]] -= sv - seg[v, p]
                seg[v, p] = sv
            # indicatore: serie di eventi a parte, dopo gli ordini
            for k in range(4):
                d = SOGLIE[k]
                cambiato = False
                for leg in range(2):
                    giu = (leg == 0) == bassoprima
                    m = Lm[p, k]
                    sorp = -1.0
                    if giu:
                        Ld = Le[p, k] * (1 - d) if m == 1 else Lr[p, k] * (1 - OMEGA * d)
                        if ll <= Ld:
                            if m == 1:
                                Lm[p, k] = -1; Le[p, k] = ll; sorp = S_CAMBIO
                            else:
                                Le[p, k] = min(Le[p, k], ll); sorp = S_OLTRE
                            Lr[p, k] = Ld
                        elif m == -1:
                            Le[p, k] = min(Le[p, k], ll)
                    else:
                        Lu = Lr[p, k] * (1 + OMEGA * d) if m == 1 else Le[p, k] * (1 + d)
                        if hh >= Lu:
                            if m == -1:
                                Lm[p, k] = 1; Le[p, k] = hh; sorp = S_CAMBIO
                            else:
                                Le[p, k] = max(Le[p, k], hh); sorp = S_OLTRE
                            Lr[p, k] = Lu
                        elif m == 1:
                            Le[p, k] = max(Le[p, k], hh)
                    if sorp >= 0:
                        Lbuf[p, k, Ln[p, k] % 50] = sorp; Ln[p, k] += 1; cambiato = True
                if cambiato and Ln[p, k] >= 50:
                    somma = 0.0
                    for a in range(50):
                        somma += Lbuf[p, k, a]
                    Delta = (somma - 50 * H1) / math.sqrt(50 * H2)
                    L = 0.5 * math.erfc(Delta / math.sqrt(2.0))
                    Lf[p, k] = 0.1 if L < 0.1 else (0.5 if L < 0.5 else 1.0)
        # chiusura di tutto a mercato alla fine
        if ultimo[i]:
            for v in range(nc):
                for p in range(npa):
                    g = gruppo[v, p]
                    if g < 0 or np.isnan(ultc[p]):
                        continue
                    sp = ults[p] * cfg_molt[v]; u = ultu[p]; sc = scarto[p]
                    for z in range(8):
                        j = testa[v, p, z]
                        while j >= 0:
                            dopo = pdop[j]
                            lato = z % 2; P = pP[j]; Qj = pQ[j]
                            if lato == 0:
                                Px = ultc[p] * (1 - sc); gua = Qj * (Px - P) * u
                            else:
                                Px = ultc[p] * (1 + sp) * (1 + sc); gua = Qj * (P - Px) * u
                                tot[v, p, SPREAD] += Qj * ultc[p] * sp * u
                            tot[v, p, SCARTO] += Qj * ultc[p] * sc * u
                            tot[v, p, REAL] += gua
                            tot[v, p, CHIUSI_FINE] += 1
                            npz[v, g] -= 1
                            if cfg_log[v]:
                                n = nlog[0]
                                log[n, 0] = pt[j]; log[n, 1] = tm[i]; log[n, 2] = p; log[n, 3] = lato; log[n, 4] = z // 2
                                log[n, 5] = pq[j]; log[n, 6] = gua / CONTO; log[n, 7] = P; log[n, 8] = Px; log[n, 9] = Qj
                                nlog[0] = n + 1
                            pdop[j] = libero[0]; libero[0] = j
                            j = dopo
                        testa[v, p, z] = -1; inv[v, p, z] = 0.0
                    nL[v, p] = 0; nS[v, p] = 0; K[v, p] = 0
                    nv = tot[v, p, REAL] + tot[v, p, TASSO] + tot[v, p, MARG]
                    G[v, g] += nv - pv[v, p]; pv[v, p] = nv
                    expo[v, g] -= val[v, p]; val[v, p] = 0
        di = fine_giorno[i]
        if di >= 0:
            for v in range(nc):
                for p in range(npa):
                    g = gruppo[v, p]
                    if g < 0 or np.isnan(ultc[p]):
                        continue
                    netto = nL[v, p] - nS[v, p]
                    if netto != 0:
                        vn = abs(netto) * ultc[p] * ultu[p]
                        segno = 1.0 if netto > 0 else -1.0
                        tas = vn * segno * rL[di, p]
                        mar = vn * mg[di, p]
                        tot[v, p, TASSO] += tas; tot[v, p, MARG] += mar
                        if tas + mar < 0:
                            tot[v, p, PAGATI] += tas + mar
                        else:
                            tot[v, p, INCASSATI] += tas + mar
                        if lira[p] and netto > 0:
                            tot[v, p, LIRA] -= vn * 0.20 / 360 * notti[di, p]
                        pv[v, p] += tas + mar; G[v, g] += tas + mar
                    coppia_g[v, di, p] = pv[v, p]
        # conto, perdita dentro il giorno, leva, pezzi
        for v in range(nc):
            for g in range(ng):
                E = CONTO + G[v, g]
                r = E / G0[v, g] - 1
                if r < peggio[v, g]:
                    peggio[v, g] = r
                if expo[v, g] > levamax[v, g] * E and E > 0:
                    levamax[v, g] = expo[v, g] / E
                if g == 0 and expo[v, g] > LEVA * E:
                    diag[v, 1] += 1
                if npz[v, g] > npzmax[v, g]:
                    npzmax[v, g] = npz[v, g]
                if di >= 0:
                    conto_g[v, di, g] = E
                    peggio_g[v, di, g] = peggio[v, g]
                    G0[v, g] = E; peggio[v, g] = 0.0
            for x in range(ncur):
                if abs(valnet[v, x]) > valmax[v, x]:
                    valmax[v, x] = abs(valnet[v, x])
