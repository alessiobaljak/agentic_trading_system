"""Prova 044: le 23.826 regole su tutte le coppie (numba), la scelta del primo tempo e le miscele."""
from __future__ import annotations
from functools import lru_cache
import numpy as np
import pandas as pd
from numba import njit, prange
from forex.ricerca import dati, esame
from forex.ricerca.prova_044 import base
from forex.ricerca.prova_044 import segnali as sg

CAL = dati.calendario()
ANNO = (CAL.year - 2016).to_numpy().astype(np.int64)
N1 = int((CAL.year <= 2020).sum())
N = len(CAL)


def _regole():
    r, nomi, famiglia = [], [], []
    for a in range(68): r.append((a, -1, -1)); nomi.append(sg.NOMI[a]); famiglia.append(("soli", sg.FAMIGLIE[a]))
    indicatore = lambda x: x[:-1] if x[-1] in "ab" else x
    for a in range(68):
        for b in range(a + 1, 68):
            if indicatore(sg.NOMI[a]) == indicatore(sg.NOMI[b]): continue
            r.append((a, b, -1)); nomi.append(f"{sg.NOMI[a]}+{sg.NOMI[b]}")
            fa, fb = sg.FAMIGLIE[a], sg.FAMIGLIE[b]; famiglia.append(("coppie", fa if fa == fb else "miste"))
    for g in range(4):
        for a in range(68):
            for f in range(6):
                r.append((a, 68 + g, 72 + f)); nomi.append(f"{sg.LUNGHE[g]}>{sg.NOMI[a]}|{sg.FILTRI[f]}"); famiglia.append(("terne", sg.FAMIGLIE[a]))
    return np.array(r, np.int64), nomi, famiglia


REGOLE, NOMI_R, FAMIGLIE_R = _regole()
assert len(REGOLE) == 3971
NR = 2 * len(REGOLE)                    # regole per durata (dritto e contrario)
TOT = 3 * NR


def scomponi(i: int):
    """numero globale -> (durata, indice della terna, segno)."""
    d, r = divmod(int(i), NR)
    return base.DURATE[d], r // 2, 1 if r % 2 == 0 else -1


def codice(i: int) -> str:
    d, r, s = scomponi(i)
    return f"{d}:{NOMI_R[r]}:{'dritto' if s == 1 else 'contrario'}"


@lru_cache(None)
def passi(coppia: str, durata: str) -> dict:
    return base.carica(coppia, durata)


def compatti(coppia: str, durata: str, sett: int = 0) -> np.ndarray:
    a = passi(coppia, durata); S = a["S"]
    if sett: S = np.roll(S, sett * base.PER_SETTIMANA[durata], axis=1)
    return np.ascontiguousarray(S[:, a["posto"]])


@njit(parallel=True, cache=False)
def giro(R, S, mossa, compera, sc, iL, iS, fl, giorno, anno, n, w, serie, somme, conti, quad, aper, voci):
    """Per regola (due versi): somme e conti per anno, somma dei quadrati e aperture per tempo, serie pesata, voci pesate."""
    tiene_serie = serie.shape[0] > 0; tiene_voci = voci.shape[0] > 0
    for r in prange(R.shape[0]):
        a = R[r, 0]; b = R[r, 1]; f = R[r, 2]
        for dv in range(2):
            o = 2 * r + dv; verso = 1 - 2 * dv; p = 0; cur = -1; acc = 0.0
            for k in range(n):
                v = S[a, k]
                if b >= 0:
                    if S[b, k] != v: v = 0
                if f >= 0:
                    if S[f, k] == 0: v = 0
                q = v * verso
                if fl[k] != 0:
                    if fl[k] == 2 or q != p: q = 0
                d = giorno[k]
                if d != cur:
                    if acc != 0.0:
                        y = anno[cur]; somme[o, y] += acc; conti[o, y] *= 1.0 + acc; quad[o, 1 if y >= 5 else 0] += acc * acc
                        if tiene_serie: serie[o, cur] += w * acc
                    cur = d; acc = 0.0
                if q == 0 and p == 0: continue
                lordo = q * mossa[k]; dif = 0.0; sl = 0.0; inte = 0.0
                if q != p:
                    if q > p: dif = (q - p) * compera[k]
                    sl = abs(q - p) * sc[k]
                    if q != 0: aper[o, 1 if anno[d] >= 5 else 0] += 1
                if q > 0: inte = iL[k]
                elif q < 0: inte = iS[k]
                acc += lordo - dif - sl + inte
                if tiene_voci:
                    t = 1 if anno[d] >= 5 else 0
                    voci[o, t, 0] += w * lordo; voci[o, t, 1] += w * dif; voci[o, t, 2] += w * sl
                    if inte > 0: voci[o, t, 3] += w * inte
                    else: voci[o, t, 4] -= w * inte
                p = q
            if acc != 0.0:
                y = anno[cur]; somme[o, y] += acc; conti[o, y] *= 1.0 + acc; quad[o, 1 if y >= 5 else 0] += acc * acc
                if tiene_serie: serie[o, cur] += w * acc


def corri(coppia, durata, R, S, solo_primo=False, w=1.0, serie=None, voci=None, costo_zero=False):
    a = passi(coppia, durata); m = len(R) * 2
    n = int(np.searchsorted(a["giorno"], N1)) if solo_primo else len(a["giorno"])
    z = np.zeros_like(a["sc"])
    compera, sc, iL, iS = (z, z, z, z) if costo_zero else (a["compera"], a["sc"], a["intL"], a["intS"])
    somme = np.zeros((m, 9)); conti = np.ones((m, 9)); quad = np.zeros((m, 2)); aper = np.zeros((m, 2), np.int64)
    serie = np.zeros((0, N), np.float32) if serie is None else serie
    voci = np.zeros((0, 2, 5)) if voci is None else voci
    giro(R, S, a["mossa"], compera, sc, iL, iS, a["bandiera"].astype(np.int64), a["giorno"], ANNO, n, w, serie, somme, conti, quad, aper, voci)
    return somme, conti, quad, aper


def intero(coppie, sett: int = 0, solo_primo: bool = False, gruppi=("28",), con_voci: bool = False, segna=None) -> dict:
    """Tutte le regole su tutte le coppie: serie dei gruppi e statistiche coppia per regola."""
    pesi = {"28": 3 / 28, "20": 3 / 20}
    out = {"serie": {g: np.zeros((TOT, N), np.float32) for g in gruppi}, "aper_g": {g: np.zeros((TOT, 2), np.int64) for g in gruppi},
           "voci": {g: np.zeros((TOT, 2, 5)) for g in gruppi} if con_voci else None,
           "somme": np.zeros((len(coppie), TOT, 9), np.float32), "conti": np.ones((len(coppie), TOT, 9), np.float32),
           "quad": np.zeros((len(coppie), TOT, 2)), "aper": np.zeros((len(coppie), TOT, 2), np.int32)}
    for i, c in enumerate(coppie):
        g = "28" if c in base.GRUPPO28 else "20"
        for j, d in enumerate(base.DURATE):
            fetta = slice(j * NR, (j + 1) * NR)
            so, co, qu, ap = corri(c, d, REGOLE, compatti(c, d, sett), solo_primo, pesi[g],
                                   out["serie"][g][fetta] if g in gruppi else None, out["voci"][g][fetta] if con_voci and g in gruppi else None)
            out["somme"][i, fetta], out["conti"][i, fetta], out["quad"][i, fetta], out["aper"][i, fetta] = so, co, qu, ap
            if g in gruppi: out["aper_g"][g][fetta] += ap
        if segna: segna(i, c)
    return out


@njit(parallel=True, cache=False)
def sharpe_t(X):
    """Sharpe annuo e t robusto di ogni riga, come esame.sharpe e esame.giorni_efficaci."""
    m, n = X.shape; sh = np.zeros(m); t = np.zeros(m)
    for i in prange(m):
        v = X[i].astype(np.float64); u = v - v.mean(); base_ = (u @ u) / n
        if base_ <= 0: continue
        sh[i] = v.mean() / np.sqrt(base_ * n / (n - 1)) * np.sqrt(260.0)
        lunga = base_
        for k in range(1, 21):
            lunga += 2.0 * (1.0 - k / 21.0) * (u[k:] @ u[:n - k]) / n
        ne = n if lunga <= 0 else max(3, min(n, int(np.round(n * base_ / lunga))))
        t[i] = sh[i] * np.sqrt(ne / 260.0)
    return sh, t


def per_anno(X: np.ndarray, anni) -> tuple:
    somma = np.zeros((len(X), len(anni))); conto = np.zeros((len(X), len(anni)))
    for j, y in enumerate(anni):
        pezzo = X[:, ANNO == y].astype(np.float64)
        somma[:, j] = pezzo.sum(axis=1); conto[:, j] = np.prod(1 + pezzo, axis=1) - 1
    return somma, conto


def scegli_gruppo(serie: np.ndarray, aper: np.ndarray):
    """Sul solo 2016-2020. Rende (scelte, quante passano)."""
    somma, conto = per_anno(serie, range(5)); ok = np.flatnonzero((somma > 0).all(axis=1) & (conto > 0).all(axis=1) & (aper[:, 0] >= 250))
    if not len(ok): return [], 0
    _, t = sharpe_t(serie[ok, :N1]); passa = ok[t >= 2.0]; tp = t[t >= 2.0]
    ordine = passa[np.argsort(-tp, kind="stable")]; scelte = []
    for i in ordine:
        x = serie[i, :N1].astype(float)
        if all(np.corrcoef(x, serie[j, :N1].astype(float))[0, 1] <= 0.7 for j in scelte): scelte.append(int(i))
        if len(scelte) == 20: break
    return scelte, int(len(passa))


def serie_coppia(coppia: str, numeri: list, sett: int = 0, solo_primo: bool = False) -> np.ndarray:
    """Serie (1 volta il conto) di alcune regole su una coppia, dallo stesso motore."""
    out = np.zeros((len(numeri), N), np.float32); numeri = np.asarray(numeri)
    for j, d in enumerate(base.DURATE):
        qui = np.flatnonzero(numeri // NR == j)
        if not len(qui): continue
        dentro = numeri[qui] % NR; terne = np.unique(dentro // 2)
        s = np.zeros((2 * len(terne), N), np.float32)
        corri(coppia, d, REGOLE[terne], compatti(coppia, d, sett), solo_primo, 1.0, s)
        out[qui] = s[2 * np.searchsorted(terne, dentro // 2) + dentro % 2]
    return out


def scegli_coppie(coppie, ris: dict, sett: int = 0, solo_primo: bool = False):
    """Sul solo 2016-2020. Rende (scelte [(coppia, regola, t)], quante passano, migliore di ogni coppia fra le candidate)."""
    candidati = []; passate = 0; migliori = []
    for i, c in enumerate(coppie):
        so = ris["somme"][i][:, :5].astype(float); co = ris["conti"][i][:, :5]
        somma = so.sum(axis=1); media = somma / N1; var = (ris["quad"][i][:, 0] - N1 * media ** 2) / (N1 - 1)
        with np.errstate(divide="ignore", invalid="ignore"):
            semplice = np.where(var > 0, media / np.sqrt(np.maximum(var, 1e-30)), 0) * np.sqrt(N1)
        ok = np.flatnonzero((so > 0).all(axis=1) & (co > 1).all(axis=1) & (ris["aper"][i][:, 0] >= 100) & (semplice >= 2.0))
        if not len(ok): continue
        t = np.zeros(len(ok))
        for a in range(0, len(ok), 2000):
            t[a:a + 2000] = sharpe_t(serie_coppia(c, ok[a:a + 2000], sett, solo_primo)[:, :N1])[1]
        buoni = t >= 2.5; passate += int(buoni.sum())
        if buoni.any():
            k = int(np.argmax(np.where(buoni, t, -np.inf))); candidati.append((c, int(ok[k]), float(t[k])))
    candidati.sort(key=lambda x: -x[2])
    return candidati[:20], passate


def regge(somma, conto) -> bool:
    """2021-2024: netto positivo e nessun anno in perdita."""
    return bool((somma > 0).all() and (conto > 0).all())


@njit(cache=False)
def posizioni(S, a, b, f, fl, verso):
    n = S.shape[1]; q = np.zeros(n); p = 0
    for k in range(n):
        v = S[a, k]
        if b >= 0 and S[b, k] != v: v = 0
        if f >= 0 and S[f, k] == 0: v = 0
        x = v * verso
        if fl[k] != 0 and (fl[k] == 2 or x != p): x = 0
        q[k] = x; p = x
    return q


def miscela(coppia: str, numeri: list, sett: int = 0, doppia: bool = False, lira: bool = False) -> dict:
    """La media delle posizioni di alcune regole su una coppia, con le spese sulla variazione netta (1 volta il conto)."""
    usate = sorted({int(i) // NR for i in numeri}); A = {j: passi(coppia, base.DURATE[j]) for j in usate}
    istanti = np.unique(np.concatenate([A[j]["te"] for j in usate])); n = len(istanti)
    Q = np.zeros(n); giorno = np.full(n, -1); prezzo = np.zeros(n)
    for j in reversed(usate):                              # la candela più corta scrive per ultima il giorno
        k = np.searchsorted(istanti, A[j]["te"]); giorno[k] = A[j]["giorno"]; prezzo[k] = A[j]["prezzo"]
    S = {j: compatti(coppia, base.DURATE[j], sett) for j in usate}
    for i in numeri:
        d, r, verso = scomponi(i); j = base.DURATE.index(d); a, b, f = REGOLE[r]
        q = posizioni(S[j], a, b, f, A[j]["bandiera"].astype(np.int64), verso)
        k = np.searchsorted(A[j]["te"], istanti, side="right") - 1
        Q += np.where(k >= 0, q[np.clip(k, 0, None)], 0)
    Q /= len(numeri); Q[-1] = 0.0
    if len(usate) == 1: c = A[usate[0]]
    else: c = base.costi(coppia, pd.to_datetime(istanti))
    mossa = np.r_[prezzo[1:] / prezzo[:-1] - 1, 0.0]; P = np.r_[0.0, Q[:-1]]; dQ = Q - P
    dif = np.maximum(dQ, 0) * c["compera"] * (2 if doppia else 1); sl = np.abs(dQ) * c["sc"]
    iL = c["intL"] - (0.20 / 360 * c["notti"] if lira and coppia.endswith("TRY") else 0)
    interessi = np.where(Q > 0, Q * iL, -Q * c["intS"])
    netto = Q * mossa - dif - sl + interessi
    return {"te": istanti, "Q": Q, "giorno": giorno, "prezzo": prezzo, "lordo": Q * mossa, "dif": dif, "sc": sl, "int": interessi, "netto": netto,
            "compera": c["compera"] * (2 if doppia else 1), "scarto": c["sc"]}


def serie_di(m: dict, cosa: str = "netto") -> np.ndarray:
    return np.bincount(m["giorno"], weights=m[cosa], minlength=N)


def serie_G(scelte: list, coppie, peso: float, sett: int = 0, **k) -> tuple:
    per = {c: miscela(c, scelte, sett, **k) for c in coppie}
    return sum(peso * serie_di(m) for m in per.values()), per
