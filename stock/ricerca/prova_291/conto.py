"""Il motore del conto della prova 291: R conti insieme (R=1 per le versioni, 100 per il segnale rimescolato).
M: K (giorni), P (chiusura corretta, ultimo valore tenuto), RAW (chiusura grezza, idem), viva (ultimo indice con barra per colonna), passa {(giorno, colonna): colonna che la continua},
px (prezzo corretto d'asta nei giorni di ribilancio), pg (grezzo), barra (c'è la barra quel giorno), spy (corretto), spy_g (grezzo), rf (rendimento giornaliero dei contanti), mese (indici di fine mese)."""
import numpy as np

COMM, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
PRESTITO, DEBITO = 0.03, 0.0675


def spese(delta, grezzo, scarto=0.0):
    quote = np.abs(delta) / grezzo
    vende = delta < 0
    return COMM * quote + scarto * np.abs(delta) + np.where(vende, SEC * np.abs(delta) + np.minimum(FINRA * quote, FINRA_MAX), 0.0)


def gira(M, scelte, spy_corto=False, corti=False, prestito=PRESTITO, compensa=False, scarto=0.0, lotti=False, conto=10000.0):
    """scelte: {indice del giorno di formazione: (lunghi R x 50, corti R x 50)}. Rende (rendimenti giorni x R dal giorno dopo la prima formazione, diario)."""
    K, P, RAW = M["K"], M["P"], M["RAW"]
    i0 = min(scelte)
    R = next(iter(scelte.values()))[0].shape[0]
    N = P.shape[1]
    r_ = np.arange(R)[:, None]
    q = np.zeros((R, N)); qs = np.zeros(R); cassa = np.full(R, conto)
    prima = np.full(R, conto); lungo = np.zeros(R); corto = np.zeros(R); corto_lotti = np.zeros(R)
    out = np.zeros((len(K) - i0, R))
    pnl = np.zeros(N); ieri = np.zeros(N)
    d = dict(forzate=0, operazioni=0, corti_voluti=0, corti_vuoti=0, senza_barra=0, sparite=0, continuate=0, spese=0.0, interessi_debito=0.0, prestito=0.0, interessi_contanti=0.0, margine_minimo=9e9)
    for t, i in enumerate(range(i0, len(K))):
        comprato = np.zeros(N)
        if t:
            nd = (K[i] - K[i - 1]).days
            debito = np.maximum(0.0, lungo - prima - (corto if compensa else 0.0))
            ii = debito * DEBITO * nd / 360
            pp = (corto_lotti if lotti else corto) * prestito * nd / 360
            cc = np.maximum(0.0, prima - lungo) * M["rf"][i]
            cassa += cc - ii - pp
            d["interessi_debito"] += ii[0]; d["prestito"] += pp[0]; d["interessi_contanti"] += cc[0]
            # chi cambia simbolo continua nell'altra serie; chi non ha più barre si chiude all'ultimo prezzo
            for c in np.flatnonzero((M["viva"] < i) & (q != 0).any(0)):
                n = M["passa"].get(int(c))
                if n is not None and M["viva"][n] >= i:
                    q[:, n] += q[:, c] * P[i - 1, c] / P[i - 1, n]; q[:, c] = 0; d["continuate"] += 1
                    ieri[n] += ieri[c]; ieri[c] = 0
                    continue
                v = q[:, c] * P[i - 1, c]
                costo = spese(-v, RAW[i - 1, c], scarto)
                cassa += v - costo
                comprato[c] -= v[0]; comprato[c] += costo[0]
                q[:, c] = 0; d["sparite"] += int(v[0] != 0); d["operazioni"] += int(v[0] != 0); d["spese"] += costo[0]
        if i in scelte or (i in M["mese"] and i != len(K) - 1):
            px = M["px"][i]; pg = M["pg"][i]; barra = M["barra"][i]
            so, sg = M["spy"][i], M["spy_g"][i]
            eq = cassa + q @ px + qs * so
            vecchio = q * px
            if i in scelte:                                    # formazione: pesi uguali
                L, S = scelte[i]
                nuovo = np.where(barra, 0.0, vecchio)          # senza barra non si scambia
                v = np.repeat((eq / 50)[:, None], L.shape[1], 1)
                nuovo[r_, L] = np.where(barra[L], v, nuovo[r_, L])
                d["senza_barra"] += int((~barra[L[0]]).sum())
                if corti:
                    quote = np.floor((eq / 50)[:, None] / pg[S])
                    nuovo[r_, S] = np.where(barra[S], -quote * pg[S], nuovo[r_, S])
                    d["corti_voluti"] += S.shape[1]; d["corti_vuoti"] += int((quote[0] == 0).sum()); d["senza_barra"] += int((~barra[S[0]]).sum())
            else:                                              # fine mese: ogni gamba torna alla quota, in proporzione
                nuovo = vecchio.copy()
                su = np.clip(vecchio, 0, None).sum(1); giu = -np.clip(vecchio, None, 0).sum(1)
                k = np.where(su > 0, eq / np.maximum(su, 1e-9), 0)[:, None]
                nuovo = np.where((vecchio > 0) & barra, vecchio * k, nuovo)
                if corti:
                    kc = np.where(giu > 0, eq / np.maximum(giu, 1e-9), 0)[:, None]
                    quote = np.round(np.abs(vecchio) * kc / pg)
                    nuovo = np.where((vecchio < 0) & barra, -quote * pg, nuovo)
            delta = nuovo - vecchio
            delta[np.abs(delta) < 1e-6] = 0.0
            costo = spese(delta, pg, scarto)
            qs_nuovo = -np.floor(eq / sg) if spy_corto else np.zeros(R)
            ds = qs_nuovo * so - qs * so
            cs = spese(ds, sg, scarto)
            cassa -= delta.sum(1) + ds + costo.sum(1) + cs
            q = np.where(barra, np.divide(nuovo, px, out=np.zeros_like(nuovo), where=px > 0), q)
            qs = qs_nuovo
            comprato += delta[0] + costo[0]
            d["spese"] += costo[0].sum() + cs[0]; d["operazioni"] += int((delta[0] != 0).sum()) + int(abs(ds[0]) > 1e-6)
        pc = P[i]; rc = RAW[i]
        val = q * pc; sv = qs * M["spy"][i]
        pnl += val[0] - ieri - comprato; ieri = val[0].copy()
        lungo = np.clip(val, 0, None).sum(1)
        corto = -np.clip(val, None, 0).sum(1) - sv
        cv = np.clip(-val, 0, None); cq = cv / rc
        corto_lotti = (np.ceil(np.round(cq, 6) / 100) * 100 * rc * (cv > 0)).sum(1) - sv
        eq = cassa + val.sum(1) + sv
        req_corti = np.where(rc < 5, np.maximum(2.5 * cq, cv), np.maximum(5 * cq, 0.30 * cv))
        req = 0.30 * np.abs(sv) + 0.25 * lungo + np.where(cv > 0, req_corti, 0).sum(1)
        if (req > 0).any():
            d["margine_minimo"] = min(d["margine_minimo"], float((eq[req > 0] / req[req > 0]).min()))
        sotto = eq < req
        if sotto.any():                                        # chiusura forzata alla chiusura del giorno
            d["forzate"] += int(sotto.sum())
            vend = np.where(sotto[:, None], -val, 0.0); vs = np.where(sotto, -sv, 0.0)
            costo = spese(vend, rc, scarto).sum(1) + spese(vs, M["spy_g"][i], scarto)
            cassa -= vend.sum(1) + vs + costo
            q[sotto] = 0; qs = np.where(sotto, 0, qs)
            eq = eq - costo; lungo = np.where(sotto, 0, lungo); corto = np.where(sotto, 0, corto); corto_lotti = np.where(sotto, 0, corto_lotti)
            if sotto[0]:
                pnl -= np.where(ieri != 0, spese(-ieri, rc, scarto), 0); ieri = np.zeros(N)
        eq = np.maximum(eq, 0.0)
        out[t] = eq / np.maximum(prima, 1e-9) - 1
        prima = eq
    # il primo giorno (formazione: solo le spese d'entrata) entra nel rendimento del giorno dopo
    out[1] = (1 + out[0]) * (1 + out[1]) - 1
    d["finale"] = float(prima[0])
    return out[1:], d, pnl
