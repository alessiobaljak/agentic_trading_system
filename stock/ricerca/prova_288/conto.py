"""Il motore del conto della prova 288: R conti insieme, spese della scheda (vedi AMBIGUITA.md)."""
import numpy as np

COMM, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
PRESTITO, DEBITO = 0.03, 0.0675


def spese(delta, prezzo_grezzo):
    """delta: dollari scambiati (positivo compra, negativo vende)."""
    quote = np.abs(delta) / prezzo_grezzo
    return COMM * quote + np.where(delta < 0, SEC * np.abs(delta) + np.minimum(FINRA * quote, FINRA_MAX), 0.0)


def gira(M, pesi, pesi_spy, R=1, conto=10000.0, prestito=PRESTITO):
    """M: K (date, la prima è il giorno di partenza), P e RAW (chiusure corretta e grezza, ultimo valore tenuto), entrate {i: (asta corretta, asta grezza)},
    spy, spy_raw. pesi: {i: R x N pesi dei titoli}; pesi_spy: {i: peso dello SPY}. Rende (rendimenti dei giorni 1.., diario)."""
    K, P, RAW, S, SR = M["K"], M["P"], M["RAW"], M["spy"], M["spy_raw"]
    N = P.shape[1]
    q = np.zeros((R, N)); qs = np.zeros(R); cassa = np.full(R, conto); prima = np.full(R, conto)
    lungo = np.zeros(R); corto = np.zeros(R); eq_ieri = np.full(R, conto)
    out = np.zeros((len(K) - 1, R))
    D = dict(acquisti=0, vendite=0, senza_prezzo=0, spese=0.0, interessi=0.0, prestito=0.0, forzate=0, margine_minimo=9e9, spy_quote_minime=9e9)
    for i in range(len(K)):
        if i:
            nd = (K[i] - K[i - 1]).days
            ii = np.maximum(0.0, lungo - eq_ieri) * DEBITO * nd / 360; pp = corto * prestito * nd / 360
            cassa -= ii + pp
            D["interessi"] += ii[0]; D["prestito"] += pp[0]
        if i in pesi or i in pesi_spy:
            if i in pesi:
                ap, ag = M["entrate"][i]
                apre = np.isfinite(ap)
                px = np.nan_to_num(np.where(apre, ap, P[i - 1])); pg = np.where(apre, ag, RAW[i - 1])
                pg = np.where(np.isfinite(pg) & (pg > 0), pg, 1.0)
            else:
                px = np.nan_to_num(P[i]); pg = np.where(RAW[i] > 0, RAW[i], 1.0); apre = px > 0
            eq = cassa + q @ px + qs * S[i]
            vecchio = q * px
            if i in pesi:
                nuovo = np.where(apre, pesi[i] * eq[:, None], 0.0)
                D["senza_prezzo"] += int(((pesi[i][0] > 0) & ~apre).sum())
            else:
                nuovo = vecchio
            delta = nuovo - vecchio
            delta[np.abs(delta) < 1e-6] = 0.0
            ws = pesi_spy.get(i)
            vs = qs * S[i] if ws is None else ws * eq
            if ws is not None and ws < 0:                                   # allo scoperto solo quote intere
                quote = np.floor(-vs / SR[i]); vs = -quote * SR[i]; D["spy_quote_minime"] = min(D["spy_quote_minime"], float(quote[0]))
            ds = vs - qs * S[i]
            ds = np.where(np.abs(ds) < 1e-6, 0.0, ds)
            costo = spese(delta, pg).sum(1) + spese(ds, SR[i])
            cassa -= delta.sum(1) + ds + costo
            q = np.divide(nuovo, px, out=q.copy(), where=px > 0)
            qs = vs / S[i]
            D["spese"] += costo[0]; D["acquisti"] += int((delta[0] > 0).sum() + (ds[0] > 0)); D["vendite"] += int((delta[0] < 0).sum() + (ds[0] < 0))
        pc = np.nan_to_num(P[i]); rc = np.where(RAW[i] > 0, RAW[i], 1.0)
        val = q * pc; sv = qs * S[i]
        lungo = val.sum(1) + np.clip(sv, 0, None); corto = -np.clip(sv, None, 0)
        eq = cassa + val.sum(1) + sv
        cq = corto / SR[i]
        req = 0.25 * val.sum(1) + 0.30 * np.clip(sv, 0, None) + np.where(corto > 0, np.maximum(5 * cq, 0.30 * corto), 0.0)
        con = req > 0
        if con.any():
            D["margine_minimo"] = min(D["margine_minimo"], float((eq[con] / req[con]).min()))
        sotto = con & (eq < req)
        if sotto.any():
            D["forzate"] += int(sotto.sum())
            vend = np.where(sotto[:, None], -val, 0.0); vs2 = np.where(sotto, -sv, 0.0)
            costo = spese(vend, rc).sum(1) + spese(vs2, SR[i])
            cassa -= vend.sum(1) + vs2 + costo
            q[sotto] = 0; qs = np.where(sotto, 0, qs); eq = eq - costo
            lungo = np.where(sotto, 0, lungo); corto = np.where(sotto, 0, corto)
        if i:
            out[i - 1] = eq / prima - 1
            prima = eq
        eq_ieri = eq
    return out, D
