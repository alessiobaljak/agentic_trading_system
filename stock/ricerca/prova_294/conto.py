"""Prova 294: motore del conto a pesi mensili, R conti insieme. Tutte le spese di stock/README.md.
M: K giorni, P chiusura corretta (ultimo valore tenuto), RAW chiusura grezza (idem), barra, viva (ultimo indice con barra), passa {colonna: colonna che la continua},
px / pg prezzo d'asta corretto / grezzo nei giorni di cambio, rf rendimento giornaliero dei contanti."""
import numpy as np

COMM, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
PRESTITO, DEBITO = 0.03, 0.0675


def spese(delta, grezzo, scarto=0.0):
    quote = np.abs(delta) / grezzo
    vende = delta < 0
    return COMM * quote + scarto * np.abs(delta) + np.where(vende, SEC * np.abs(delta) + np.minimum(FINRA * quote, FINRA_MAX), 0.0)


def pesi(v, tetto=0.10):
    """Pesi per valore di borsa con tetto; con meno di 10 società ognuna 10% e il resto in contanti."""
    n = len(v)
    if n == 0:
        return v
    if n <= round(1 / tetto):
        return np.full(n, tetto)
    w = v / v.sum(); fisso = np.zeros(n, bool)
    while True:
        sopra = (w > tetto + 1e-12) & ~fisso
        if not sopra.any():
            return w
        fisso |= sopra
        w = np.where(fisso, tetto, v / v[~fisso].sum() * (1 - tetto * fisso.sum()))


def gira(M, scelte, R=1, prestito=PRESTITO, compensa=False, scarto=0.0, lotti=False, intere=True, conto=10000.0):
    """scelte: {indice del giorno di cambio: matrice R x N dei pesi (positivi lunghi, negativi corti)}. Rende (rendimenti giorni x R dal giorno dopo il primo cambio, diario)."""
    K, P, RAW = M["K"], M["P"], M["RAW"]
    i0 = min(scelte)
    N = P.shape[1]
    q = np.zeros((R, N)); cassa = np.full(R, conto)
    prima = np.full(R, conto); lungo = np.zeros(R); corto = np.zeros(R); corto_lotti = np.zeros(R)
    out = np.zeros((len(K) - i0, R))
    d = dict(forzate=0, operazioni=0, corti_voluti=0, corti_non_aperti=0, lunghi_voluti=0, senza_barra=0, sparite=0, continuate=0, spese=0.0, interessi_debito=0.0,
             prestito=0.0, interessi_contanti=0.0, margine_minimo=9e9, cambi=0, netta=0.0, lorda=0.0, azzerati=0)
    for t, i in enumerate(range(i0, len(K))):
        if t:
            nd = (K[i] - K[i - 1]).days
            debito = np.maximum(0.0, lungo - prima - (corto if compensa else 0.0))
            ii = debito * DEBITO * nd / 360
            pp = (corto_lotti if lotti else corto) * prestito * nd / 360
            cc = np.maximum(0.0, prima - lungo) * M["rf"][i]
            cassa += cc - ii - pp
            d["interessi_debito"] += ii[0]; d["prestito"] += pp[0]; d["interessi_contanti"] += cc[0]
            for c in np.flatnonzero((M["viva"] < i) & (q != 0).any(0)):
                n = M["passa"].get(int(c))
                if n is not None and M["viva"][n] >= i:
                    q[:, n] += q[:, c] * P[i - 1, c] / P[i - 1, n]; q[:, c] = 0; d["continuate"] += 1
                    continue
                v = q[:, c] * P[i - 1, c]
                costo = spese(-v, RAW[i - 1, c], scarto)
                cassa += v - costo
                q[:, c] = 0; d["sparite"] += int(v[0] != 0); d["operazioni"] += int(v[0] != 0); d["spese"] += costo[0]
        if i in scelte:
            W = scelte[i]; px = M["px"][i]; pg = M["pg"][i]; barra = M["barra"][i]
            vecchio = q * px
            eq = cassa + vecchio.sum(1)
            obiettivo = W * eq[:, None]
            if intere:
                obiettivo = np.where(W < 0, -np.floor(-obiettivo / pg) * pg, obiettivo)
            nuovo = np.where(barra, obiettivo, vecchio)
            d["cambi"] += 1
            d["corti_voluti"] += int((W[0] < 0).sum()); d["corti_non_aperti"] += int(((W[0] < 0) & barra & (obiettivo[0] == 0)).sum())
            d["lunghi_voluti"] += int((W[0] > 0).sum()); d["senza_barra"] += int(((W[0] != 0) & ~barra).sum())
            delta = nuovo - vecchio
            delta[np.abs(delta) < 1e-6] = 0.0
            costo = spese(delta, pg, scarto)
            cassa -= delta.sum(1) + costo.sum(1)
            q = np.where(barra, np.divide(nuovo, px, out=np.zeros_like(nuovo), where=px > 0), q)
            d["spese"] += costo[0].sum(); d["operazioni"] += int((delta[0] != 0).sum())
        pc = P[i]; rc = RAW[i]
        val = q * pc
        lungo = np.clip(val, 0, None).sum(1); corto = -np.clip(val, None, 0).sum(1)
        cv = np.clip(-val, 0, None); cq = cv / rc
        corto_lotti = (np.ceil(np.round(cq, 6) / 100) * 100 * rc * (cv > 0)).sum(1)
        eq = cassa + val.sum(1)
        req = 0.25 * lungo + np.where(cv > 0, np.where(rc < 5, np.maximum(2.5 * cq, cv), np.maximum(5 * cq, 0.30 * cv)), 0).sum(1)
        if (req > 0).any():
            d["margine_minimo"] = min(d["margine_minimo"], float((eq[req > 0] / req[req > 0]).min()))
        sotto = (eq < req) & (req > 0)
        if sotto.any():                                        # chiusura forzata alla chiusura del giorno
            d["forzate"] += int(sotto.sum())
            vend = np.where(sotto[:, None], -val, 0.0)
            costo = spese(vend, rc, scarto).sum(1)
            cassa -= vend.sum(1) + costo
            q[sotto] = 0
            eq = eq - costo; lungo = np.where(sotto, 0, lungo); corto = np.where(sotto, 0, corto); corto_lotti = np.where(sotto, 0, corto_lotti)
        d["azzerati"] += int((eq < 0).sum())
        eq = np.maximum(eq, 0.0)
        if eq[0] > 0:
            d["netta"] += (lungo[0] - corto[0]) / eq[0]; d["lorda"] += (lungo[0] + corto[0]) / eq[0]
        out[t] = eq / np.maximum(prima, 1e-9) - 1
        prima = eq
    d["netta"] /= len(out); d["lorda"] /= len(out)
    out[1] = (1 + out[0]) * (1 + out[1]) - 1                   # le spese d'entrata stanno nel primo giorno della serie
    d["finale"] = float(prima[0])
    return out[1:], d
