"""Prova 28: motore dei pesi mensili con deriva e dei segnali (regole: REGOLE.md; letture: VERIFICA.md). Non legge nulla dopo il 31/12/2024.

Convenzioni (VERIFICA.md): tutti i segnali al giorno t usano solo dati fino alla chiusura di t; l'ordine mensile e' alla chiusura del primo giorno
di borsa del mese (t+1) con il segnale dell'ultimo giorno del mese prima; la posizione guadagna dal giorno dopo l'ordine.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_028 import griglia as gr

TASSA_SEC = gr.TASSA_SEC
PRESTITO = gr.PRESTITO_ANNUO
PRIMO_GIORNO = pd.Timestamp("1996-03-18")
SIMBOLI = gr.PAESI + gr.CLASSI             # 21 colonne: 0..16 paesi, 17 SPY, 18 TLT, 19 IEF, 20 GLD
N_P = len(gr.PAESI)
I_SPY, I_TLT, I_IEF, I_GLD = 17, 18, 19, 20
SPREAD = np.array([gr.COSTO_LATO[s] for s in SIMBOLI])
SEME = 28   # nessun caso: il motore e' deterministico (parita' risolte con l'ordine dei simboli)


@dataclass
class Pannello:
    date: pd.DatetimeIndex
    A: np.ndarray        # chiusura aggiustata (T x 21), NaN prima della nascita
    O: np.ndarray        # apertura aggiustata
    V: np.ndarray        # volume
    R: np.ndarray        # rendimento giornaliero aggiustato (NaN prima della nascita; riga 0 NaN)
    giorni_cal: np.ndarray  # giorni di calendario dal giorno prima

    @classmethod
    def da_dati(cls) -> "Pannello":
        from stock.ricerca.prova_028.scarica import scarica
        spy = vault.taglia(scarica("SPY"))
        date = spy.index[spy.index >= PRIMO_GIORNO]
        T = len(date)
        A, O, V = (np.full((T, len(SIMBOLI)), np.nan) for _ in range(3))
        for j, s in enumerate(SIMBOLI):
            d = vault.taglia(scarica(s))
            vault.controlla_serie(d)
            d = d.reindex(date)
            A[:, j], V[:, j] = d["AdjClose"].to_numpy(float), d["Volume"].to_numpy(float)
            O[:, j] = (d["Open"] * d["AdjClose"] / d["Close"]).to_numpy(float)
        return cls.da_matrici(date, A, O, V)

    @classmethod
    def da_matrici(cls, date, A, O, V) -> "Pannello":
        R = np.full_like(A, np.nan)
        R[1:] = A[1:] / A[:-1] - 1
        cal = np.zeros(len(date))
        cal[1:] = np.diff(date.values).astype("timedelta64[D]").astype(float)
        return cls(date, A, O, V, R, cal)


# ---------------------------------------------------------------------------------------------------- motore con deriva
def simula(R: np.ndarray, bersagli: dict, spread: np.ndarray, giorni_cal: np.ndarray, spread_tassa: float = TASSA_SEC) -> dict:
    """R: rendimenti (T x n, i NaN valgono 0 ma un peso su un NaN e' un errore). bersagli: {indice del giorno dell'ordine: pesi bersaglio}.
    L'ordine e' alla chiusura del giorno; il guadagno comincia il giorno dopo. Pesi in frazione del capitale (lungo +, corto -), lasciati andare."""
    T, n = R.shape
    if not bersagli:
        raise RuntimeError("nessun giorno con il segnale")
    i0 = min(bersagli)
    w = np.zeros(n)
    netto = np.full(T, np.nan); lordo = np.full(T, np.nan); costo = np.full(T, np.nan); esp = np.full(T, np.nan); scambio = np.full(T, np.nan)
    for d in range(i0, T):
        r = R[d]
        if d > i0:
            if np.any((w != 0) & np.isnan(r)):
                raise RuntimeError(f"peso su un fondo senza prezzo al giorno {d}")
            r0 = np.nan_to_num(r)
            ret = float(w @ r0)
            prest = PRESTITO / 365.0 * giorni_cal[d] * float(-w[w < 0].sum())
            esp[d] = float(np.abs(w).sum())
            w = w * (1 + r0) / (1 + ret)
        else:
            ret, prest, esp[d] = 0.0, 0.0, 0.0
        c = prest
        sc = 0.0
        if d in bersagli:
            nuovo = bersagli[d]
            dw = nuovo - w
            sc = float(np.abs(dw).sum())
            c += float(np.abs(dw) @ spread) + spread_tassa * float(np.clip(-dw, 0, None).sum())
            w = nuovo.copy()
        lordo[d], costo[d], netto[d], scambio[d] = ret, c, ret - c, sc
    idx = slice(i0, T)
    return {"inizio": i0, "netta": netto[idx], "senza_costi": lordo[idx], "costi": costo[idx], "esposizione": esp[idx], "scambio": scambio[idx]}


# ---------------------------------------------------------------------------------------------------- calendario
def giorni_ordine_mensili(date: pd.DatetimeIndex) -> list[int]:
    """Indici del primo giorno di borsa di ogni mese (escluso il giorno 0: serve un giorno di segnale prima)."""
    m = date.year * 12 + date.month
    return [i for i in range(1, len(date)) if m[i] != m[i - 1]]


def giorni_ordine_ogni(i_primo: int, T: int, H: int) -> list[int]:
    return list(range(i_primo, T, H))


# ---------------------------------------------------------------------------------------------------- segnali (solo passato)
def rend(A: np.ndarray, K: int, S: int = 0) -> np.ndarray:
    # prezzo(t-S) / prezzo(t-K) - 1
    num = pd.DataFrame(A).shift(S).to_numpy()
    den = pd.DataFrame(A).shift(K).to_numpy()
    return num / den - 1


def dev(R: np.ndarray, K: int) -> np.ndarray:
    return pd.DataFrame(R).rolling(K).std(ddof=1).to_numpy()


def media(A: np.ndarray, L: int) -> np.ndarray:
    return pd.DataFrame(A).rolling(L).mean().to_numpy()


def massimo(A: np.ndarray, L: int) -> np.ndarray:
    return pd.DataFrame(A).rolling(L).max().to_numpy()


def indice_cesto(R: np.ndarray) -> np.ndarray:
    """Indice dei rendimenti medi giornalieri dei 17 fondi (serve solo per i segnali di G)."""
    r = R[:, :N_P].mean(axis=1)           # NaN alla riga 0
    out = np.full(len(r), np.nan)
    out[0] = 1.0
    out[1:] = np.cumprod(1 + r[1:])
    return out


def rend_mensili(date: pd.DatetimeIndex, A: np.ndarray) -> dict:
    """{(anno, mese): rendimento del mese (T... fondi)} per i mesi con il mese prima gia' dentro i dati (il primo, marzo 1996, e' incompleto: fuori)."""
    ym = date.year * 12 + date.month - 1
    ultimo = {}
    for i, k in enumerate(ym):
        ultimo[k] = i
    out = {}
    for k, i in ultimo.items():
        if (k - 1) in ultimo:
            out[(k // 12, k % 12 + 1)] = A[i, :N_P] / A[ultimo[k - 1], :N_P] - 1
    return out


def punteggio_stagione(date: pd.DatetimeIndex, A: np.ndarray, i_ordine: int) -> np.ndarray | None:
    """Media dei rendimenti mensili dello stesso mese di calendario del giorno dell'ordine negli anni prima (almeno 5); solo mesi gia' finiti."""
    mr = _MR_CACHE.get((len(A), float(np.nansum(A[:50, 0]))))
    if mr is None:
        mr = _MR_CACHE[(len(A), float(np.nansum(A[:50, 0])))] = rend_mensili(date, A)
    y, m = date[i_ordine].year, date[i_ordine].month
    v = [mr[(a, m)] for a in range(1996, y) if (a, m) in mr]
    return np.mean(v, axis=0) if len(v) >= 5 else None


_MR_CACHE: dict = {}


# ---------------------------------------------------------------------------------------------------- bersagli
def pesi_da_classifica(s: np.ndarray, Q: int, lato: str) -> np.ndarray | None:
    """s: punteggi dei 17 fondi. Migliori Q comprati; 'pari': peggiori Q venduti, meta' capitale per lato; 'lungo': tutto il capitale sui Q migliori."""
    if np.any(np.isnan(s)):
        return None
    ordine = np.argsort(-s, kind="stable")
    w = np.zeros(len(SIMBOLI))
    if lato == "pari":
        w[ordine[:Q]] = 0.5 / Q
        w[ordine[-Q:]] = -0.5 / Q
    else:
        w[ordine[:Q]] = 1.0 / Q
    return w


def bersagli_classifica(S: np.ndarray, ordini: list[int], Q: int, lato: str) -> dict:
    out = {}
    for i in ordini:
        w = pesi_da_classifica(S[i - 1, :N_P], Q, lato)
        if w is not None:
            out[i] = w
    return out


def peso_cesto(valore: float) -> np.ndarray:
    w = np.zeros(len(SIMBOLI)); w[:N_P] = valore / N_P
    return w


def bersagli_B(P: Pannello, regola: str, lato: str, cosa: str, ordini: list[int]) -> dict:
    A = P.A
    if regola.startswith("sopra_media_"):
        L = int(regola.split("_")[-1]); M = media(A, L)
        valido = ~np.isnan(M); pos = A > M
    else:
        K = int(regola.split("_")[1]); Rk = rend(A, K)
        valido = ~np.isnan(Rk); pos = Rk > 0
    cols = list(range(N_P)) if cosa == "cesto_paesi" else [I_SPY]
    out = {}
    for i in ordini:
        t = i - 1
        if not all(valido[t, c] for c in cols):
            continue
        w = np.zeros(len(SIMBOLI))
        for c in cols:
            peso = 1.0 / len(cols)
            if pos[t, c]:
                w[c] = peso
            elif lato == "pari":
                w[c] = -peso
        out[i] = w
    return out


def prezzo_classi(P: Pannello) -> np.ndarray:
    """5 classi: SPY, cesto paesi (indice), TLT, IEF, GLD."""
    return np.column_stack([P.A[:, I_SPY], indice_cesto(P.R), P.A[:, I_TLT], P.A[:, I_IEF], P.A[:, I_GLD]])


def pesi_classi(c: np.ndarray) -> np.ndarray:
    """c: pesi sulle 5 classi (SPY, cesto, TLT, IEF, GLD) -> 21 colonne (il cesto si spezza sui 17 fondi)."""
    w = np.zeros(len(SIMBOLI))
    w[I_SPY], w[I_TLT], w[I_IEF], w[I_GLD] = c[0], c[2], c[3], c[4]
    w[:N_P] += c[1] / N_P
    return w


def bersagli_G(P: Pannello, nome: str, par: dict, ordini: list[int]) -> dict:
    X = prezzo_classi(P)
    Rc = np.full_like(X, np.nan); Rc[1:] = X[1:] / X[:-1] - 1
    L = int(nome.split("_")[-1]) if nome.split("_")[-1].isdigit() else 252
    gld_ok = pd.DataFrame(P.A[:, I_GLD]).rolling(L).count().to_numpy()[:, 0] >= L     # finestra intera di GLD (e dal 2004-11-19)
    out = {}
    if nome.startswith("faber_5_classi_media"):
        M = media(X, L)
        for i in ordini:
            t = i - 1
            if not gld_ok[t] or np.any(np.isnan(M[t])):
                continue
            out[i] = pesi_classi(np.where(X[t] > M[t], 0.2, 0.0))
    elif nome.startswith("migliori_"):
        K = int(nome.split("_")[1]); R252 = rend(X, 252)
        gld_ok = pd.DataFrame(P.A[:, I_GLD]).rolling(252).count().to_numpy()[:, 0] >= 252
        for i in ordini:
            t = i - 1
            if not gld_ok[t] or np.any(np.isnan(R252[t])):
                continue
            ordine = np.argsort(-R252[t], kind="stable")[:K]
            c = np.zeros(5)
            for k in ordine:
                if par["filtro_positivo"] == "no" or R252[t, k] > 0:
                    c[k] = 1.0 / K
            out[i] = pesi_classi(c)
    elif nome.startswith("doppio_slancio"):
        RL = rend(X, L)
        for i in ordini:
            t = i - 1
            if not gld_ok[t] or np.any(np.isnan(RL[t, [0, 1, 3]])) :
                continue
            c = np.zeros(5)
            k = 0 if RL[t, 0] >= RL[t, 1] else 1
            if RL[t, k] > 0:
                c[k] = 1.0
            else:
                c[3] = 1.0
            out[i] = pesi_classi(c)
    elif nome.startswith("inverso_volatilita"):
        D = dev(Rc[:, [0, 2, 4]], L)
        for i in ordini:
            t = i - 1
            if not gld_ok[t] or np.any(np.isnan(D[t])) or np.any(D[t] <= 0):
                continue
            inv = 1.0 / D[t]; inv = inv / inv.sum()
            c = np.zeros(5); c[0], c[2], c[4] = inv
            out[i] = pesi_classi(c)
    else:
        raise ValueError(nome)
    return out


def bersagli_K(P: Pannello, K: int, ordini: list[int]) -> dict:
    D = dev(P.R[:, [I_SPY]], K)[:, 0] * math.sqrt(252)
    out = {}
    for i in ordini:
        d = D[i - 1]
        if np.isnan(d) or d <= 0:
            continue
        w = np.zeros(len(SIMBOLI)); w[I_SPY] = min(1.0, max(0.0, 0.10 / d))
        out[i] = w
    return out


def bersagli_E_stagione(P: Pannello, Q: int, lato: str, ordini: list[int]) -> dict:
    out = {}
    for i in ordini:
        s = punteggio_stagione(P.date, P.A, i)
        if s is None:
            continue
        w = pesi_da_classifica(s, Q, lato)
        if w is not None:
            out[i] = w
    return out


def bersagli_E_nov_apr(P: Pannello, cosa: str, ordini: list[int]) -> dict:
    out = {}
    for i in ordini:
        dentro = P.date[i].month in (11, 12, 1, 2, 3, 4)
        w = np.zeros(len(SIMBOLI))
        if dentro:
            if cosa == "SPY":
                w[I_SPY] = 1.0
            else:
                w = peso_cesto(1.0)
        out[i] = w
    return out


# ---------------------------------------------------------------------------------------------------- famiglia F (la notte)
def simula_F(P: Pannello, universo: list[str], seg: str, soglia: float, lato: str) -> dict:
    """Entrata alla chiusura di t, uscita all'apertura di t+1; il guadagno e' assegnato al giorno t+1. Serie dal giorno 2 (primo t con segnale: 1)."""
    cols = [SIMBOLI.index(s) for s in universo]
    T, n = len(P.date), len(cols)
    r_spy = P.R[:, I_SPY][:, None]
    sig = np.repeat(r_spy, n, axis=1) if seg == "rend_spy" else r_spy - P.R[:, cols]
    if lato == "lungo":
        w = (sig > soglia).astype(float) / n
    else:
        w = ((sig > soglia).astype(float) - (sig < -soglia).astype(float)) / n
    w[np.isnan(sig)] = 0.0
    w[T - 1] = 0.0                                   # l'ultimo giorno non c'e' una notte dopo
    ov = P.O[1:, cols] / P.A[:-1, cols] - 1          # notte dopo t, per t = 0..T-2
    if np.any(np.isnan(ov[1:])):
        raise RuntimeError("apertura o chiusura mancante per la notte")
    w = w[:-1]
    pnl = (w * np.nan_to_num(ov)).sum(axis=1)
    sp = SPREAD[cols]
    notti = P.giorni_cal[1:]                         # notti fra t e t+1
    prest = PRESTITO / 365.0 * notti * (-np.where(w < 0, w, 0.0)).sum(axis=1)
    scambi = 2 * np.abs(w).sum(axis=1)
    costo = 2 * (np.abs(w) * sp).sum(axis=1) + TASSA_SEC * np.abs(w).sum(axis=1) + prest
    sl = slice(1, None)                              # t = 1.. (giorno del guadagno 2..)
    return {"inizio": 2, "netta": (pnl - costo)[sl], "senza_costi": pnl[sl], "costi": costo[sl], "esposizione": np.abs(w).sum(axis=1)[sl],
            "scambio": scambi[sl], "w": w[sl], "ov": ov[sl]}


# ---------------------------------------------------------------------------------------------------- una variante
def variante(P: Pannello, v: dict) -> dict:
    fam, nome = v["famiglia"][0], v["segnale"]
    T = len(P.date)
    mens = giorni_ordine_mensili(P.date)
    A, R = P.A, P.R
    if fam == "A":
        K, S = (int(x) for x in nome.split("_")[1:])
        return simula(R, bersagli_classifica(pad(rend(A[:, :N_P], K, S)), mens, v["Q"], v["lato"]), SPREAD, P.giorni_cal)
    if fam == "B":
        return simula(R, bersagli_B(P, nome, v["lato"], v["cosa"], mens), SPREAD, P.giorni_cal)
    if fam == "C":
        K = int(nome.split("_")[-1]); S = -rend(A[:, :N_P], K)
        S = pad(S)
        primo = next(i for i in range(1, T) if not np.any(np.isnan(S[i - 1, :N_P])))
        return simula(R, bersagli_classifica(S, giorni_ordine_ogni(primo, T, v["H"]), v["Q"], "pari"), SPREAD, P.giorni_cal)
    if fam == "D":
        K = int(nome.split("_")[-1])
        return simula(R, bersagli_classifica(pad(-dev(R[:, :N_P], K)), mens, v["Q"], v["lato"]), SPREAD, P.giorni_cal)
    if fam == "E":
        if nome == "novembre_aprile":
            return simula(R, bersagli_E_nov_apr(P, v["cosa"], mens), SPREAD, P.giorni_cal)
        return simula(R, bersagli_E_stagione(P, v["Q"], v["lato"], mens), SPREAD, P.giorni_cal)
    if fam == "F":
        univ = {"EWJ": ["EWJ"], "asia4": gr.ASIA, "europa10": gr.EUROPA}[v["universo"]]
        return simula_F(P, univ, nome, v["soglia"], v["lato"])
    if fam == "G":
        return simula(R, bersagli_G(P, nome, v, mens), SPREAD, P.giorni_cal)
    if fam == "H":
        K = int(nome.split("_")[-1])
        return simula(R, bersagli_classifica(pad(-rend(A[:, :N_P], K)), mens, v["Q"], "pari"), SPREAD, P.giorni_cal)
    if fam == "I":
        return simula(R, bersagli_classifica(pad(A[:, :N_P] / massimo(A[:, :N_P], 252)), mens, v["Q"], v["lato"]), SPREAD, P.giorni_cal)
    if fam == "K":
        return simula(R, bersagli_K(P, int(nome.split("_")[-1]), mens), SPREAD, P.giorni_cal)
    raise ValueError(fam)


def pad(S: np.ndarray) -> np.ndarray:
    """Porta una matrice di segnali dei 17 fondi a 21 colonne (le altre NaN: non servono)."""
    out = np.full((S.shape[0], len(SIMBOLI)), np.nan)
    out[:, : S.shape[1]] = S
    return out
