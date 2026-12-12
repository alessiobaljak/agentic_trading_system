"""Prova 19: il motore delle operazioni in giornata (regole: REGOLE.md, letture: VERIFICA.md).
Ogni operazione e' una riga: strumento-giorno r, barra d'entrata e, verso (+1 lungo, -1 corto), barra d'uscita x (apertura di x; x >= 389 = chiusura della barra 388),
eventuale stop e obiettivo. Mai la barra del segnale: l'entrata e' alla apertura di e, il segnale usa le barre fino a e-1."""
from __future__ import annotations

import numpy as np

# costi per lato (frazione del valore)
C_MERCATO, C_PRIMI5, C_STOP, C_LIMITE = 0.0002, 0.0004, 0.0004, 0.00005
SEC, FINRA = 0.0000206, 0.000166
FINE = 389           # x = 389: uscita alla chiusura della barra 388
CENT = 0.01 - 1e-4   # l'obiettivo vale solo se superato di almeno 1 centesimo (meno 0,0001: i prezzi hanno errori di virgola mobile al centesimo esatto)
AR = np.arange(390)


def prima_vera(mask: np.ndarray, lo, hi) -> np.ndarray:
    """Per ogni riga la prima barra k in [lo, hi] con mask vera, altrimenti -1."""
    n = len(mask)
    lo = np.broadcast_to(np.asarray(lo), (n,)); hi = np.broadcast_to(np.asarray(hi), (n,))
    m = mask & (AR[None, :] >= lo[:, None]) & (AR[None, :] <= hi[:, None])
    i = m.argmax(1)
    return np.where(m[np.arange(n), i], i, -1)


def operazioni(P, r, e, lato, x=None, stop=None, target=None, target_add=None, limite=False, ritardo=0) -> dict:
    """Esegue le operazioni. r, e, lato, x, stop, target, target_add: vettori della stessa lunghezza.
    target_add: obiettivo = prezzo d'entrata + lato * target_add. limite: copia con ordine limite in entrata (chiusura della barra e-1, valido e, e+1, e+2)."""
    r = np.asarray(r); e = np.asarray(e).astype(int); lato = np.asarray(lato).astype(float)
    m = len(r)
    if m == 0:
        return _vuoto()
    ar_m = np.arange(m)
    x = np.full(m, FINE) if x is None else np.asarray(x).astype(int)
    ee = e + ritardo
    xx = np.where(x >= FINE, FINE, np.minimum(x + ritardo, FINE))
    O, H, L, C = P.O, P.H, P.L, P.C
    eseguita = np.ones(m, bool)
    if limite:
        lim = C[r, e - 1].astype(float)
        f = np.full(m, -1)
        for d in (2, 1, 0):          # la prima barra utile vince: si parte dall'ultima
            b = ee + d
            tocca = np.where(lato > 0, L[r, b] < lim, H[r, b] > lim)
            f = np.where(tocca, b, f)
        eseguita = f >= 0
        p_in = lim
        s0 = f + 1
        c_in = np.full(m, C_LIMITE)
    else:
        p_in = O[r, ee].astype(float)
        s0 = ee
        c_in = np.where(ee <= 4, C_PRIMI5, C_MERCATO)
    xx = np.maximum(xx, np.where(eseguita, np.maximum(s0, 0), 0))     # l'uscita non prima dell'entrata
    p_out = np.where(xx >= FINE, C[r, 388], O[r, np.minimum(xx, 389)]).astype(float)
    c_out = np.full(m, C_MERCATO)
    if stop is not None or target is not None or target_add is not None:
        fine_ctrl = np.where(xx >= FINE, 388, xx - 1)
        win = (AR[None, :] >= s0[:, None]) & (AR[None, :] <= fine_ctrl[:, None])
        Hr, Lr, Or = H[r], L[r], O[r]
        long_ = (lato > 0)[:, None]
        bs = np.full(m, -1); bt = np.full(m, -1)
        if stop is not None:
            st = np.asarray(stop, float)[:, None]
            colpito = np.where(long_, Lr <= st, Hr >= st) & win
            bs = np.where(colpito.any(1), colpito.argmax(1), -1)
        if target is not None or target_add is not None:
            tg = (np.asarray(target, float) if target is not None else p_in + lato * np.asarray(target_add, float))
            tgm = tg[:, None]
            colpito = np.where(long_, Hr >= tgm + CENT, Lr <= tgm - CENT) & win
            bt = np.where(colpito.any(1), colpito.argmax(1), -1)
        usa_stop = (bs >= 0) & ((bt < 0) | (bs <= bt))
        usa_tg = (bt >= 0) & ~usa_stop
        if stop is not None:
            ob = Or[ar_m, np.maximum(bs, 0)].astype(float)
            sp = np.asarray(stop, float)
            ps = np.where(lato > 0, np.where(ob <= sp, ob, sp), np.where(ob >= sp, ob, sp))
            p_out = np.where(usa_stop, ps, p_out)
            c_out = np.where(usa_stop, C_STOP, c_out)
        if target is not None or target_add is not None:
            p_out = np.where(usa_tg, tg, p_out)
    lordo = lato * (p_out / p_in - 1)
    prezzo_vendita = np.where(lato > 0, p_out, p_in)
    valore_vendita = np.where(lato > 0, p_out / p_in, 1.0)
    tassa = (SEC + FINRA / prezzo_vendita) * valore_vendita
    spese = c_in + c_out * (p_out / p_in)
    return {"r": r, "lato": lato, "eseguita": eseguita, "lordo": np.where(eseguita, lordo, 0.0), "c_in": c_in, "c_out": c_out,
            "spese": np.where(eseguita, spese, 0.0), "tassa": np.where(eseguita, tassa, 0.0), "p_out_rel": p_out / p_in, "e": ee}


def _vuoto() -> dict:
    z = np.zeros(0)
    return {"r": z.astype(int), "lato": z, "eseguita": z.astype(bool), "lordo": z, "c_in": z, "c_out": z, "spese": z, "tassa": z, "p_out_rel": z, "e": z.astype(int)}


def netto(op: dict, kc: float = 1.0, senza_salti: bool = False) -> np.ndarray:
    """Rendimento netto per operazione. kc = moltiplicatore delle spese (2 = costi doppi; le tasse non cambiano)."""
    lordo = op["lordo"]
    if senza_salti:
        lordo = np.where(lordo > 1.0, 0.0, lordo)
    return np.where(op["eseguita"], lordo - kc * op["spese"] - op["tassa"], 0.0)


def serie(P, op: dict, peso, kc: float = 1.0, senza_salti: bool = False, senza_costi: bool = False) -> np.ndarray:
    """Rendimento giornaliero (nd,): somma peso * netto delle operazioni del giorno."""
    if len(op["r"]) == 0:
        return np.zeros(P.nd)
    n = op["lordo"] if senza_costi else netto(op, kc, senza_salti)
    if senza_costi and senza_salti:
        n = np.where(op["lordo"] > 1.0, 0.0, op["lordo"])
    w = np.broadcast_to(np.asarray(peso, float), n.shape)
    return np.bincount(P.day[op["r"]], weights=w * n, minlength=P.nd)
