"""Il motore del conto della prova 316: R conti insieme (ripreso dal motore della prova 288), spese della scheda (vedi AMBIGUITA.md)."""
import numpy as np

COMM, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
PRESTITO, DEBITO, SCARTO_SPY = 0.03, 0.0675, 0.0002


def spese(delta, prezzo_grezzo):
    """delta: dollari scambiati (positivo compra, negativo vende)."""
    quote = np.abs(delta) / prezzo_grezzo
    return COMM * quote + np.where(delta < 0, SEC * np.abs(delta) + np.minimum(FINRA * quote, FINRA_MAX), 0.0)


def gira(M, scelte, copertura, R=1, conto=10000.0, prestito=PRESTITO, compensa=False):
    """M: K (date, la prima è il giorno della prima entrata), P e RAW (chiusura corretta e grezza, ultimo valore tenuto), ultimo (indice dell'ultima
    barra di ogni titolo), entrate {i: (asta corretta, asta grezza)}, spy, spy_raw, mese (vero nelle ultime sedute del mese).
    scelte: {i: R x N pesi, negativi = venduti}; copertura: True = SPY venduto per il valore dei comprati. Rende (rendimenti, diario)."""
    K, P, RAW, S, SR = M["K"], M["P"], M["RAW"], M["spy"], M["spy_raw"]
    N = P.shape[1]
    q = np.zeros((R, N)); qs = np.zeros(R); cassa = np.full(R, conto); prima = np.full(R, conto); eq_ieri = np.full(R, conto)
    lungo = np.zeros(R); corto = np.zeros(R)
    out = np.zeros((len(K), R))
    D = dict(acquisti=0, vendite=0, senza_prezzo=0, sparite=0, spese=0.0, interessi=0.0, prestito=0.0, forzate=0, margine_minimo=9e9, gamba_venduta=[], spy_su_voluto=[], senza_quota=0, voluti_corti=0)

    def ordine_spy(i, bersaglio):
        """bersaglio: dollari di SPY da tenere venduti (>= 0); quote intere."""
        nonlocal qs, cassa
        vs = -np.floor(bersaglio / SR[i]) * SR[i]
        if bersaglio[0] > 0: D["spy_su_voluto"].append(float(-vs[0] / bersaglio[0]))
        ds = vs - qs * S[i]; ds = np.where(np.abs(ds) < 1e-6, 0.0, ds)
        costo = spese(ds, SR[i]) + SCARTO_SPY * np.abs(ds)
        cassa -= ds + costo; qs = vs / S[i]
        D["spese"] += costo[0]; D["acquisti"] += int(ds[0] > 0); D["vendite"] += int(ds[0] < 0)

    for i in range(len(K)):
        if i:
            nd = (K[i] - K[i - 1]).days
            base = lungo - eq_ieri - (corto if compensa else 0)
            ii = np.maximum(0.0, base) * DEBITO * nd / 360; pp = corto * prestito * nd / 360
            cassa -= ii + pp
            D["interessi"] += ii[0]; D["prestito"] += pp[0]
            via = np.flatnonzero((M["ultimo"] == i - 1) & (q != 0).any(0))       # società sparita: chiusa all'ultimo prezzo
            if len(via):
                d = -q[:, via] * P[i - 1, via]; costo = spese(d, RAW[i - 1, via]).sum(1)
                cassa -= d.sum(1) + costo; q[:, via] = 0
                D["spese"] += costo[0]; D["sparite"] += int((d[0] != 0).sum())
        if i in scelte:
            w = scelte[i]; ap, ag = M["entrate"][i]; apre = np.isfinite(ap)
            px = np.nan_to_num(np.where(apre, ap, P[max(i - 1, 0)])); pg = np.where(apre, ag, RAW[max(i - 1, 0)])
            pg = np.where(np.isfinite(pg) & (pg > 0), pg, 1.0)
            eq = cassa + q @ px + qs * S[i]
            nuovo = np.where(apre, w * eq[:, None], 0.0)
            venduti = w < 0
            if venduti.any():
                nuovo = np.where(venduti & apre, -np.floor(np.abs(w) * eq[:, None] / pg) * pg, nuovo)
                D["gamba_venduta"].append(float(-nuovo[0][venduti[0]].sum() / eq[0]))
                D["voluti_corti"] += int(venduti[0].sum()); D["senza_quota"] += int((venduti[0] & (nuovo[0] == 0)).sum())
            D["senza_prezzo"] += int(((w[0] != 0) & ~apre).sum())
            delta = nuovo - q * px
            delta[np.abs(delta) < 1e-6] = 0.0
            costo = spese(delta, pg).sum(1)
            cassa -= delta.sum(1) + costo
            q = np.divide(nuovo, px, out=np.zeros_like(q), where=px > 0)
            D["spese"] += costo[0]; D["acquisti"] += int((delta[0] > 0).sum()); D["vendite"] += int((delta[0] < 0).sum())
        if copertura and (i in scelte or M["mese"][i]):
            vivi = M["ultimo"] >= i                                           # chi è sparito non si copre più
            ordine_spy(i, np.clip(q * vivi, 0, None) @ np.nan_to_num(P[i]))
        pc = np.nan_to_num(P[i]); rc = np.where(RAW[i] > 0, RAW[i], 1.0)
        val = q * pc; sv = qs * S[i]
        lunghi = np.clip(val, 0, None); corti = -np.clip(val, None, 0); quote_c = corti / rc
        lungo = lunghi.sum(1); corto = corti.sum(1) - sv
        eq = cassa + val.sum(1) + sv
        req_c = np.where(corti > 0, np.where(rc >= 5, np.maximum(5 * quote_c, 0.30 * corti), np.maximum(2.5 * quote_c, corti)), 0.0)
        req = 0.25 * lungo + req_c.sum(1) - 0.30 * sv
        con = req > 0
        if con.any():
            D["margine_minimo"] = min(D["margine_minimo"], float((eq[con] / req[con]).min()))
        sotto = con & (eq < req)
        if sotto.any():
            D["forzate"] += int(sotto.sum())
            d = np.where(sotto[:, None], -val, 0.0); ds = np.where(sotto, -sv, 0.0)
            costo = spese(d, rc).sum(1) + spese(ds, SR[i]) + SCARTO_SPY * np.abs(ds)
            cassa -= d.sum(1) + ds + costo
            q[sotto] = 0; qs = np.where(sotto, 0, qs); eq = eq - costo
            lungo = np.where(sotto, 0, lungo); corto = np.where(sotto, 0, corto)
        out[i] = eq / prima - 1
        prima = eq; eq_ieri = eq
    return out, D
