"""Il motore del conto della prova 272: R conti insieme (R=1 per le versioni, 1000 per il segnale rimescolato), stesse spese.
M: dizionario con K (date), P (chiusura corretta, ultimo valore tenuto), RAW (chiusura grezza, idem), entrate {indice del giorno: (prezzo corretto d'asta, prezzo grezzo d'asta)},
spy (apertura e chiusura corrette, apertura e chiusura grezze)."""
import numpy as np

COMM, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
PRESTITO, DEBITO = 0.03, 0.0675


def spese(delta_valore, prezzo_grezzo):
    """delta_valore: dollari scambiati (positivo compra, negativo vende), R x N."""
    quote = np.abs(delta_valore) / prezzo_grezzo
    vende = delta_valore < 0
    return COMM * quote + np.where(vende, SEC * np.abs(delta_valore) + np.minimum(FINRA * quote, FINRA_MAX), 0.0)


def gira(M, scelte, w_spy, w_lunghi=0.30, w_corti=0.30, n=50, prestito=PRESTITO, compensa=False, conto=10000.0):
    """scelte: {indice del giorno d'entrata: (lunghi R x n, corti R x n oppure None)} con indici di colonna. Rende (rendimenti giorni x R, diario)."""
    K, P, RAW = M["K"], M["P"], M["RAW"]
    giorni = [i for i in range(min(scelte), len(K))]
    R = next(iter(scelte.values()))[0].shape[0]
    N = P.shape[1]
    q = np.zeros((R, N)); qs = np.zeros(R); cassa = np.full(R, conto)
    prima = np.full(R, conto); lungo = np.zeros(R); corto = np.zeros(R)
    out = np.zeros((len(giorni), R))
    diario = dict(forzate=0, corti_voluti=0, corti_vuoti=0, senza_prezzo=0, spese=0.0, interessi=0.0, prestito=0.0, scambiato=0.0, equity_media=0.0, margine_minimo=9e9)
    for t, i in enumerate(giorni):
        if t:
            nd = (K[i] - K[i - 1]).days
            debito = np.maximum(0.0, lungo - prima - (corto if compensa else 0.0))
            ii = debito * DEBITO * nd / 360; pp = corto * prestito * nd / 360
            cassa -= ii + pp
            diario["interessi"] += ii[0]; diario["prestito"] += pp[0]
        if i in scelte:
            lunghi, corti = scelte[i]
            ap_a, ap_g = M["entrate"][i]
            apre = ~np.isnan(ap_a)                                             # ha la barra quel giorno
            px = np.where(apre, ap_a, np.nan_to_num(P[i - 1]))                  # chi non scambia si chiude all'ultima chiusura
            pg = np.where(apre, ap_g, np.nan_to_num(RAW[i - 1], nan=1.0))
            px = np.nan_to_num(px); pg = np.where(pg > 0, pg, 1.0)
            so, sg = M["spy_ap"][i], M["spy_ap_g"][i]
            eq = cassa + q @ px + qs * so
            vecchio = q * px
            nuovo = np.zeros((R, N)); r = np.arange(R)[:, None]
            v = (w_lunghi * eq / n)[:, None]
            nuovo[r, lunghi] = np.where(apre[lunghi], v, 0.0)
            diario["senza_prezzo"] += int((~apre[lunghi[0]]).sum())
            if corti is not None and w_corti > 0:
                vc = (w_corti * eq / n)[:, None]
                quote = np.floor(vc / pg[corti])
                nuovo[r, corti] = np.where(apre[corti], -quote * pg[corti], 0.0)
                diario["corti_voluti"] += corti.shape[1]; diario["corti_vuoti"] += int((quote[0] == 0).sum())
                diario["senza_prezzo"] += int((~apre[corti[0]]).sum())
            delta = nuovo - vecchio
            delta[np.abs(delta) < 1e-9] = 0.0
            costo = spese(delta, pg).sum(1)
            ds = w_spy * eq - qs * so
            costo += spese(ds, sg)
            cassa -= delta.sum(1) + ds + costo
            q = np.divide(nuovo, px, out=np.zeros_like(nuovo), where=px > 0)
            qs = w_spy * eq / so
            diario["spese"] += costo[0]; diario["scambiato"] += (np.abs(delta[0]).sum() + abs(ds[0])) / eq[0]
        pc = np.nan_to_num(P[i]); rc = np.where(RAW[i] > 0, RAW[i], 1.0)
        val = q * pc; sv = qs * M["spy_ch"][i]
        lungo = np.clip(val, 0, None).sum(1) + sv
        corto = -np.clip(val, None, 0).sum(1)
        eq = cassa + val.sum(1) + sv
        cv = np.clip(-val, 0, None); cq = cv / rc
        req_corti = np.where(rc < 5, np.maximum(2.5 * cq, cv), np.maximum(5 * cq, 0.30 * cv))
        req = 0.30 * sv + 0.25 * np.clip(val, 0, None).sum(1) + np.where(cv > 0, req_corti, 0).sum(1)
        diario["margine_minimo"] = min(diario["margine_minimo"], float((eq / np.maximum(req, 1e-9)).min()))
        sotto = eq < req
        if sotto.any():                                                        # chiusura forzata alla chiusura del giorno
            diario["forzate"] += int(sotto.sum())
            vend = np.where(sotto[:, None], -val, 0.0); vs = np.where(sotto, -sv, 0.0)
            costo = spese(vend, rc).sum(1) + spese(vs, M["spy_ch_g"][i])
            cassa -= vend.sum(1) + vs + costo
            q[sotto] = 0; qs = np.where(sotto, 0, qs)
            eq = eq - costo; lungo = np.where(sotto, 0, lungo); corto = np.where(sotto, 0, corto)
        out[t] = eq / prima - 1
        prima = eq
        diario["equity_media"] += eq[0]
    diario["equity_media"] /= len(giorni)
    return out, diario
