"""Il motore del conto della prova 293: R conti insieme (R=1 per le versioni, 100 per il segnale rimescolato), stesse spese.
M: K (date), P (chiusura corretta, ultimo valore tenuto), RAW (chiusura grezza, idem), entrate {indice del giorno: (prezzo corretto d'asta, grezzo d'asta)},
cr (rendimento giornaliero dei contanti). scelte: {indice del giorno: (lunghi R x n, corti R x n)}; n = 0 vuol dire mese in contanti."""
import numpy as np

COMM, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
PRESTITO, DEBITO = 0.03, 0.0675


def spese(delta_valore, prezzo_grezzo):
    quote = np.abs(delta_valore) / prezzo_grezzo
    vende = delta_valore < 0
    return np.where(quote > 0, COMM * quote + np.where(vende, SEC * np.abs(delta_valore) + np.minimum(FINRA * quote, FINRA_MAX), 0.0), 0.0)


def gira(M, scelte, peso=1.0, prestito=PRESTITO, compensa=False, conto=10000.0):
    """Rende (rendimenti giorni x R, diario del primo conto). Il primo giorno della serie è la prima entrata."""
    K, P, RAW, cr = M["K"], M["P"], M["RAW"], M["cr"]
    i0 = min(scelte)
    R = scelte[i0][0].shape[0]; N = P.shape[1]
    q = np.zeros((R, N)); cassa = np.full(R, conto); prima = np.full(R, conto); lungo = np.zeros(R); corto = np.zeros(R)
    out = np.zeros((len(K) - i0, R))
    d = dict(forzate=0, aperte_lunghe=0, aperte_corte=0, corti_voluti=0, corti_non_aperti=0, senza_prezzo=0, scambi=0, spese_scambio=0.0, interessi_debito=0.0,
             prestito=0.0, interessi_incassati=0.0, margine_minimo=9e9, mesi_in_contanti=0, ribilanciamenti=0)
    for t, i in enumerate(range(i0, len(K))):
        if t:
            nd = (K[i] - K[i - 1]).days
            debito = np.maximum(0.0, lungo - prima - (corto if compensa else 0.0)) * DEBITO * nd / 360
            pp = corto * prestito * nd / 360
            inc = np.maximum(0.0, prima - lungo) * cr[i]             # il ricavato dei corti non frutta
            cassa += inc - debito - pp
            d["interessi_debito"] += debito[0]; d["prestito"] += pp[0]; d["interessi_incassati"] += inc[0]
        px = np.nan_to_num(P[i]); pg = np.where(RAW[i] > 0, RAW[i], 1.0)
        if i in scelte:
            lunghi, corti = scelte[i]
            ap_a, ap_g = M["entrate"][i]
            apre = ~np.isnan(ap_a)                                   # ha la barra quel giorno
            px = np.where(apre, np.nan_to_num(ap_a), px); pg = np.where(apre & (np.nan_to_num(ap_g) > 0), np.nan_to_num(ap_g), pg)
            eq = cassa + q @ px
            vecchio = q * px
            nuovo = np.zeros((R, N)); n = lunghi.shape[1]
            d["ribilanciamenti"] += 1
            if n:
                r = np.arange(R)[:, None]
                v = (peso * eq / n)[:, None]
                nuovo[r, lunghi] = np.where(apre[lunghi], v, 0.0)
                quote = np.floor(v / pg[corti])                      # corti a quote intere
                nuovo[r, corti] = np.where(apre[corti], -quote * pg[corti], 0.0)
                d["aperte_lunghe"] += int(apre[lunghi[0]].sum()); d["corti_voluti"] += n
                d["corti_non_aperti"] += int(((quote[0] == 0) & apre[corti[0]]).sum())
                d["aperte_corte"] += int(((quote[0] > 0) & apre[corti[0]]).sum())
                d["senza_prezzo"] += int((~apre[lunghi[0]]).sum() + (~apre[corti[0]]).sum())
            else:
                d["mesi_in_contanti"] += 1
            delta = nuovo - vecchio
            delta[np.abs(delta) < 1e-9] = 0.0
            costo = spese(delta, pg).sum(1)
            cassa -= delta.sum(1) + costo
            q = np.divide(nuovo, px, out=np.zeros_like(nuovo), where=px > 0)
            d["scambi"] += int((delta[0] != 0).sum()); d["spese_scambio"] += costo[0]
        val = q * px
        lungo = np.clip(val, 0, None).sum(1); corto = -np.clip(val, None, 0).sum(1)
        eq = cassa + val.sum(1)
        cv = np.clip(-val, 0, None); cq = cv / pg
        req_corti = np.where(pg < 5, np.maximum(2.5 * cq, cv), np.maximum(5 * cq, 0.30 * cv))
        req = 0.25 * lungo + np.where(cv > 0, req_corti, 0).sum(1)
        attivi = req > 0
        if attivi[0]:
            d["margine_minimo"] = min(d["margine_minimo"], float(eq[0] / req[0]))
        sotto = attivi & (eq < req)
        if sotto.any():                                              # chiusura forzata alla chiusura del giorno
            d["forzate"] += int(sotto.sum())
            vend = np.where(sotto[:, None], -val, 0.0)
            costo = spese(vend, pg).sum(1)
            cassa -= vend.sum(1) + costo
            q[sotto] = 0; eq = eq - costo; lungo = np.where(sotto, 0, lungo); corto = np.where(sotto, 0, corto)
        out[t] = eq / prima - 1
        prima = eq
    return out, d
