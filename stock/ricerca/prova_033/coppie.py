"""Prova 33: le coppie di azioni (regole: REGOLE.md; letture: VERIFICA.md). Funzioni pure su matrici giorni x titoli (come prova_018.fabbrica).

Niente sguardo nel futuro: la scelta delle coppie di un gruppo che parte al giorno t usa solo le righe t-F ... t-1; il segnale del giorno s usa
solo righe fino a s; l'ordine è alla chiusura di s+1; la posizione dopo la chiusura del giorno u dipende solo da righe fino a u.
"""
from __future__ import annotations

import numpy as np

DURATA = 126            # giorni di borsa di vita di un gruppo (t ... t+125)
GRUPPI = 6              # gruppi sovrapposti: 1/6 del capitale ciascuno
STOP = 3.0              # chiusura forzata a 3 sigma nel verso della perdita
CHIUDI_B = 0.5          # famiglia B: chiusura a 0,5 sigma dallo zero
CRITICO_EG = -3.34      # valore critico di Engle e Granger al 5% (due serie, residuo con costante): «p < 0,05»
MAX_APERTURE = 2        # una apertura + una sola riapertura dopo una chiusura per incrocio
MIN_PREZZO = 5.0


def ammessi_formazione(C: np.ndarray, ammessi_t: np.ndarray, t: int, F: int) -> np.ndarray:
    """Indici (colonne) dei titoli ammessi del mese di t con tutte le F chiusure di t-F..t-1 e chiusura di t-1 almeno 5 $."""
    f = C[t - F:t]
    ok = ammessi_t & np.isfinite(f).all(0) & (f[-1] >= MIN_PREZZO)
    return np.flatnonzero(ok)


def _coppie_ordinate(idx: np.ndarray, valore: np.ndarray, P: int, maschera: np.ndarray | None, crescente: bool = True) -> list[tuple[int, int, float]]:
    """Le P coppie (i<j in ordine di colonna = ordine alfabetico) con valore minore; maschera = coppie ammesse (n x n)."""
    n = len(idx)
    iu, ju = np.triu_indices(n, 1)
    v = valore[iu, ju]
    ok = np.isfinite(v)
    if maschera is not None:
        ok &= maschera[iu, ju]
    cand = np.flatnonzero(ok)
    if len(cand) == 0:
        return []
    k = min(P, len(cand))
    sel = cand[np.argpartition(v[cand], k - 1)[:k]]
    sel = sel[np.argsort(v[sel], kind="stable")]
    return [(int(idx[iu[s]]), int(idx[ju[s]]), float(v[s])) for s in sel]


def scegli_distanza(C: np.ndarray, ammessi_t: np.ndarray, t: int, F: int, P: int, settore: np.ndarray | None) -> list[tuple[int, int, float]]:
    """Famiglia A: le P coppie con somma minore dei quadrati delle differenze dei prezzi normalizzati (partono da 1 a t-F).
    Usa solo C[t-F:t]. settore = None: tutte; altrimenti solo coppie con lo stesso settore (diverso da 0)."""
    idx = ammessi_formazione(C, ammessi_t, t, F)
    if len(idx) < 2:
        return []
    Z = C[t - F:t][:, idx]
    Z = Z / Z[0]
    G = Z.T @ Z
    q = np.diag(G)
    ssd = q[:, None] + q[None, :] - 2.0 * G
    m = None
    if settore is not None:
        s = settore[idx]
        m = (s[:, None] == s[None, :]) & (s[:, None] > 0)
    return _coppie_ordinate(idx, ssd, P, m)


def adf_residui(L: np.ndarray, i: int) -> np.ndarray:
    """Statistica di Dickey-Fuller aumentata (1 ritardo, senza costante) del residuo della regressione di L[:, i] su L[:, j], per ogni j (nan per j <= i)."""
    F, n = L.shape
    out = np.full(n, np.nan)
    if i >= n - 1:
        return out
    Y = L[:, i:i + 1]
    X = L[:, i + 1:]
    xm, ym = X.mean(0), Y.mean()
    xc, yc = X - xm, Y - ym
    b = (xc * yc).sum(0) / (xc * xc).sum(0)
    e = yc - xc * b                                  # F x m (la costante è tolta con le medie)
    de = np.diff(e, axis=0)
    y, x1, x2 = de[1:], e[1:-1], de[:-1]
    s11, s12, s22 = (x1 * x1).sum(0), (x1 * x2).sum(0), (x2 * x2).sum(0)
    sy1, sy2, syy = (y * x1).sum(0), (y * x2).sum(0), (y * y).sum(0)
    det = s11 * s22 - s12 ** 2
    with np.errstate(divide="ignore", invalid="ignore"):
        g = (sy1 * s22 - sy2 * s12) / det
        d = (s11 * sy2 - s12 * sy1) / det
        ssr = np.maximum(syy - g * sy1 - d * sy2, 0.0)
        s2 = ssr / (len(y) - 2)
        out[i + 1:] = g / np.sqrt(s2 * s22 / det)
    return out


def scegli_residuo(C: np.ndarray, ammessi_t: np.ndarray, t: int, F: int, P: int) -> list[tuple[int, int, float]]:
    """Famiglia B: coppie con statistica di Dickey-Fuller del residuo sotto il valore critico (-3,34), le P più negative. Usa solo C[t-F:t].
    Restituisce (A, B, statistica); la regressione la rifà `parametri_residuo`."""
    idx = ammessi_formazione(C, ammessi_t, t, F)
    n = len(idx)
    if n < 2:
        return []
    L = np.log(C[t - F:t][:, idx])
    stat = np.full((n, n), np.nan)
    for i in range(n - 1):
        stat[i] = adf_residui(L, i)
    stat[~(stat < CRITICO_EG)] = np.nan
    return _coppie_ordinate(idx, stat, P, None)


def parametri_residuo(C: np.ndarray, t: int, F: int, a: int, b: int) -> tuple[float, float, float]:
    """(costante, pendenza, sigma) della regressione di ln(A) su ln(B) nella formazione t-F..t-1 (sigma = dev. standard del residuo, n-1)."""
    ya, xb = np.log(C[t - F:t, a]), np.log(C[t - F:t, b])
    beta = float(np.cov(xb, ya, ddof=1)[0, 1] / xb.var(ddof=1))
    alfa = float(ya.mean() - beta * xb.mean())
    e = ya - alfa - beta * xb
    return alfa, beta, float(e.std(ddof=1))


def eventi_coppia(d: np.ndarray, validi: np.ndarray, t: int, fine: int, sigma: float, K: float, chiudi: float) -> list[tuple[int, int, int, str]]:
    """Macchina a stati di una coppia in un gruppo. d = differenza (A) o residuo (B) per ogni riga del pannello (servono le righe t-1 ... fine);
    validi = chiusure di tutte e due le gambe presenti. Restituisce [(entrata e, uscita x, segno o, causa)]: posizione tenuta dopo le chiusure e ... x-1.
    o = +1 se alla segnalazione la differenza era sopra (gamba A venduta, B comprata). Cause: incrocio, perdita, scadenza."""
    ev: list[tuple[int, int, int, str]] = []
    aperture = 0
    s = t
    aperto = False
    bloccata = False
    e = 0
    o = 0
    while s <= fine - 1:
        if not aperto:
            if (not bloccata and aperture < MAX_APERTURE and abs(d[s]) > K * sigma and abs(d[s - 1]) <= K * sigma
                    and validi[s] and validi[s + 1] and s + 1 <= fine - 1):
                o = 1 if d[s] > 0 else -1
                e = s + 1
                aperto = True
                aperture += 1
                s = e
                continue
            s += 1
        else:
            v = o * d[s]
            if v > STOP * sigma:
                ev.append((e, s + 1, o, "perdita"))
                aperto, bloccata = False, True
                s += 1
                continue
            if v <= chiudi * sigma:
                ev.append((e, s + 1, o, "incrocio"))
                aperto = False
                s += 1
                continue
            s += 1
    if aperto:
        ev.append((e, fine, o, "scadenza"))
    return ev


def costruisci_posizioni(C: np.ndarray, Cf: np.ndarray, ammessi: np.ndarray, date_mese: list[int], F: int, P: int, K: float, famiglia: str,
                         scelte: dict, settore: np.ndarray | None = None) -> tuple[np.ndarray, list[dict]]:
    """S (T x N): azioni tenute dopo la chiusura di ogni giorno (lunghe positive, corte negative), capitale di riferimento 1.
    date_mese = indici (righe) del primo giorno di borsa di ogni mese in cui parte un gruppo. scelte[(t)] = lista delle coppie del gruppo
    (A, B, valore) già scelte con i dati fino a t-1. Restituisce S e l'elenco delle operazioni (una per apertura)."""
    T, N = C.shape
    S = np.zeros((T, N))
    ops: list[dict] = []
    validi_cols = np.isfinite(C)
    for t in date_mese:
        coppie = scelte.get(t, [])
        if not coppie:
            continue
        fine = min(t + DURATA - 1, T - 1)
        w = 1.0 / GRUPPI / (2.0 * P)
        for a, b, _ in coppie:
            validi = validi_cols[:, a] & validi_cols[:, b]
            if famiglia == "A":
                za = Cf[t - F:fine + 1, a] / C[t - F, a]
                zb = Cf[t - F:fine + 1, b] / C[t - F, b]
                dd = np.full(T, np.nan)
                dd[t - F:fine + 1] = za - zb
                sigma = float((za[:F] - zb[:F]).std(ddof=1))
                chiudi = 0.0
            else:
                alfa, beta, sigma = parametri_residuo(C, t, F, a, b)
                dd = np.full(T, np.nan)
                dd[t - 1:fine + 1] = np.log(Cf[t - 1:fine + 1, a]) - alfa - beta * np.log(Cf[t - 1:fine + 1, b])
                chiudi = CHIUDI_B
            if not (sigma > 0 and np.isfinite(sigma)):
                continue
            for e, x, o, causa in eventi_coppia(dd, validi, t, fine, sigma, K, chiudi):
                S[e:x, a] += -o * w / Cf[e, a]
                S[e:x, b] += o * w / Cf[e, b]
                ops.append({"gruppo": t, "A": a, "B": b, "entrata": e, "uscita": x, "durata": x - e, "causa": causa})
    return S, ops
