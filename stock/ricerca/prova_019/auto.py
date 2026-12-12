"""Prova 19, famiglia 11: la ricerca automatica con dati nascosti, in avanti a un anno alla volta (REGOLE.md famiglia 11; VERIFICA.md A9).
Per ogni anno y = 2019...2024 il modello e' addestrato sugli anni precedenti (meno gli ultimi 5 giorni di seduta) e usato solo su y. Nessuna regolazione."""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from stock.ricerca.prova_019.motore import FINE
from stock.ricerca.prova_019.segnali import _piano

SEME = 19
TEMPI = np.arange(30, 331, 30)           # 30, 60, ..., 330
ORIZZONTI = (15, 30, 60)
ANNI = range(2019, 2025)
FUORI = 5


def caratteristiche(P):
    """(n, 11, 14): solo barre fino a k-1; i movimenti divisi per U."""
    n = P.n
    ar = np.arange(n)
    U = P.U.astype(float)
    sp = P.riga_spy[P.day]
    Hmax = np.maximum.accumulate(P.H, axis=1)
    Lmin = np.minimum.accumulate(P.L, axis=1)
    F = np.full((n, len(TEMPI), 14), np.nan, np.float32)
    for i, k in enumerate(TEMPI):
        c1 = P.C[:, k - 1].astype(float)
        col = []
        for Lw in (5, 15, 30, 60):
            a = max(k - Lw, 0)
            col.append((c1 / P.O[:, a] - 1) / U)
        col.append((c1 / P.O[:, 0] - 1) / U)
        col.append(P.g / U)
        col.append((c1 - P.vwap[:, k - 1]) / (U * c1))
        col.append(P.rho(max(k - 15, 0), k - 1))
        rg = Hmax[:, k - 1].astype(float) - Lmin[:, k - 1]
        col.append(np.where(rg > 0, (c1 - Lmin[:, k - 1]) / np.where(rg > 0, rg, 1), 0.5))
        col.append(np.full(n, float(k)))
        s = np.maximum(sp, 0)
        cs = P.C[s, k - 1].astype(float)
        col.append(np.where(sp >= 0, (cs / P.O[s, max(k - 30, 0)] - 1) / U[s], np.nan))
        col.append(np.where(sp >= 0, (cs / P.O[s, 0] - 1) / U[s], np.nan))
        col.append((P.PDC / P.PDC2 - 1) / U)
        col.append(U * 100)
        F[:, i, :] = np.stack(col, axis=1)
    return F


def obiettivo(P, h):
    """(n, 11): (prezzo d'uscita / apertura di k - 1) / U; uscita all'apertura di k+h, oltre la fine la chiusura della barra 388."""
    Y = np.full((P.n, len(TEMPI)), np.nan, np.float32)
    for i, k in enumerate(TEMPI):
        px = P.C[:, 388] if k + h >= FINE else P.O[:, k + h]
        Y[:, i] = (px / P.O[:, k] - 1) / P.U
    return Y


def piani_auto(P, log=print):
    """Ritorna {(h, modello, q): piano} per le 12 varianti, e un dizionario di informazioni."""
    F = caratteristiche(P)
    anno = P.date.year.to_numpy()[P.day]
    nd = P.date
    prima_del_anno = {y: int(np.searchsorted(nd.to_numpy(), np.datetime64(f"{y}-01-01"))) for y in ANNI}
    fin = np.isfinite(F).all(axis=2)                                      # (n, 11)
    out, info = {}, {"anni": {}}
    for h in ORIZZONTI:
        Y = obiettivo(P, h)
        buoni = fin & np.isfinite(Y)
        scelti = {(m, q): [] for m in ("ridge", "alberi") for q in (95, 99)}
        for y in ANNI:
            lim = prima_del_anno[y] - FUORI                               # giorni con indice < lim per l'addestramento
            tr = buoni & (P.day[:, None] < lim)
            te = fin & (anno[:, None] == y)
            Xtr, ytr = F[tr], Y[tr]
            Xte = F[te]
            sc = StandardScaler().fit(Xtr)
            modelli = {"ridge": Ridge(alpha=10.0), "alberi": HistGradientBoostingRegressor(
                max_depth=3, learning_rate=0.05, max_iter=200, min_samples_leaf=2000, l2_regularization=1.0, random_state=SEME)}
            for nome, mod in modelli.items():
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    mod.fit(sc.transform(Xtr), ytr)
                ptr = np.abs(mod.predict(sc.transform(Xtr)))
                pte = mod.predict(sc.transform(Xte))
                info["anni"][f"{h}|{nome}|{y}"] = {"esempi_addestramento": int(len(ytr)), "esempi_prova": int(len(pte)),
                                                   "corr_in_campione": float(np.corrcoef(mod.predict(sc.transform(Xtr)), ytr)[0, 1])}
                ri, ki = np.nonzero(te)
                for q in (95, 99):
                    soglia = np.percentile(ptr, q)
                    scelti[(nome, q)].append((ri, ki, pte, soglia))
            log(f"auto h={h} anno {y}: addestramento {len(ytr)} esempi")
        for (nome, q), lst in scelti.items():
            R, K, S = [], [], []
            for ri, ki, pte, soglia in lst:
                forte = np.abs(pte) > soglia
                R.append(ri[forte]); K.append(ki[forte]); S.append(np.sign(pte[forte]))
            R, K, S = np.concatenate(R), np.concatenate(K), np.concatenate(S)
            # il primo scatto del giorno per strumento: righe (strumento-giorno) uniche, tempo minimo
            o = np.lexsort((K, R))
            R, K, S = R[o], K[o], S[o]
            primo = np.concatenate([[True], R[1:] != R[:-1]])
            R, K, S = R[primo], K[primo], S[primo]
            kk = TEMPI[K]
            out[(h, nome, q)] = _piano(R, kk, S, x=kk + h, P=P)
    return out, info
