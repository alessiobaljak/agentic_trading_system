"""Prova 31: l'universo per valore di borsa (regole: REGOLE.md; letture: VERIFICA.md). Solo dati noti al giorno d, mai prezzi
aggiustati per frazionamenti futuri nel valore di borsa."""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path(__file__).resolve().parents[3]
DATI = RADICE / "stock/ricerca/dati"
SEC = DATI / "p22_sec"
N_UNIVERSO = 500
PREZZO_MINIMO = 5.0
VALIDITA_FATTO = 400          # giorni di calendario
CONCETTO = "EntityCommonStockSharesOutstanding"
MOTIVI = ["senza_cik", "senza_fatto", "fatto_vecchio", "senza_prezzo", "prezzo_sotto_5", "senza_fattore_frazionamento"]


# ---------------------------------------------------------------------------------------------------- lettura
def fatti_azioni(simbolo_cik: dict, simboli) -> dict:
    """simbolo -> (date di deposito np.datetime64[D] ordinate, azioni). Uno per giorno di deposito: data di riferimento piu' recente,
    poi valore piu' alto (VERIFICA.md punto 1)."""
    out = {}
    for s in simboli:
        c = simbolo_cik.get(s)
        f = SEC / f"fatti_{int(c):010d}.json.gz" if c is not None else None
        if f is None or not f.exists():
            continue
        with gzip.open(f, "rt") as fh:
            ft = pd.DataFrame(json.load(fh), columns=["c", "start", "end", "val", "filed", "form", "unit"])
        ft = ft[ft["c"] == CONCETTO][["end", "val", "filed"]]
        ft = ft[ft["val"].astype(float) > 0]
        if ft.empty:
            continue
        ft = ft.assign(val=ft["val"].astype(float)).sort_values(["filed", "end", "val"]).drop_duplicates("filed", keep="last")
        out[s] = (ft["filed"].to_numpy("datetime64[D]"), ft["val"].to_numpy(float))
    return out


def prezzi_raw_e_fattore(simboli, date: pd.DatetimeIndex):
    """(giorni di borsa del file, Close non aggiustato, fattore a = Close con frazionamenti / Close non aggiustato), matrici giorni x simboli."""
    raw = pd.read_csv(DATI / "p20_raw_universo.csv.gz", usecols=["simbolo", "ora", "Close"], keep_default_na=False, dtype={"simbolo": str})
    spl = pd.read_csv(DATI / "p20_split_universo.csv.gz", usecols=["simbolo", "ora", "Close"], keep_default_na=False, dtype={"simbolo": str})
    R = raw.pivot(index="ora", columns="simbolo", values="Close").reindex(columns=simboli)
    S = spl.pivot(index="ora", columns="simbolo", values="Close").reindex(columns=simboli).reindex(R.index)
    R.index = pd.DatetimeIndex(R.index)
    S.index = R.index
    A = S / R
    return R.index, R.to_numpy(float), A.to_numpy(float)


# ---------------------------------------------------------------------------------------------------- il conto (puro, provabile)
def valore_di_borsa_mese(d, giorni, Craw, Afill, fatti: dict, simboli, con_cik: set):
    """Valore di borsa di ogni simbolo al giorno d (np.datetime64 D). `giorni` (np.datetime64 D ordinati) sono le righe di Craw e Afill
    (Afill gia' riempita in avanti). Restituisce (valore array N con NaN dove escluso, motivo array N di stringhe vuote dove ammesso)."""
    N = len(simboli)
    val = np.full(N, np.nan)
    mot = np.array([""] * N, dtype=object)
    i_d = int(np.searchsorted(giorni, d, side="left")) - 1          # ultimo giorno di borsa strettamente prima di d
    for j, s in enumerate(simboli):
        p = Craw[i_d, j] if i_d >= 0 else np.nan
        if not np.isfinite(p):
            mot[j] = "senza_prezzo"
            continue
        if p < PREZZO_MINIMO:
            mot[j] = "prezzo_sotto_5"
            continue
        if s not in con_cik:
            mot[j] = "senza_cik"
            continue
        if s not in fatti:
            mot[j] = "senza_fatto"
            continue
        filed, azioni = fatti[s]
        k = int(np.searchsorted(filed, d, side="left")) - 1         # ultimo deposito strettamente prima di d
        if k < 0:
            mot[j] = "senza_fatto"
            continue
        f = filed[k]
        if (d - f) > np.timedelta64(VALIDITA_FATTO, "D"):
            mot[j] = "fatto_vecchio"
            continue
        i_f = int(np.searchsorted(giorni, f, side="left")) - 1      # ultimo giorno con dato strettamente prima di f
        a_f = Afill[i_f, j] if i_f >= 0 else np.nan
        a_d = Afill[i_d, j]
        if not (np.isfinite(a_f) and np.isfinite(a_d) and a_d > 0):
            mot[j] = "senza_fattore_frazionamento"
            continue
        S = a_d / a_f                                                # solo i frazionamenti fra f e d (VERIFICA.md punto 17: il verso)
        val[j] = azioni[k] * S * p
    return val, mot


def classifica_mese(val: np.ndarray, simboli, n: int = N_UNIVERSO) -> np.ndarray:
    """Indici delle prime n per valore (parita': ordine alfabetico del simbolo)."""
    ok = np.flatnonzero(np.isfinite(val))
    ordine = sorted(ok, key=lambda j: (-val[j], simboli[j]))
    return np.array(ordine[:n], int)


def universo(simboli, date: pd.DatetimeIndex, n: int = N_UNIVERSO):
    """Per ogni mese del pannello: (rango T x N con -1 dove fuori, valore T x N, tabella dei conti). Il rango vale per tutti i giorni del mese."""
    sc = json.loads((SEC / "simboli_cik.json").read_text())
    con_cik = {s for s in simboli if s in sc}
    fatti = fatti_azioni(sc, [s for s in simboli if s in con_cik])
    gg, Craw, A = prezzi_raw_e_fattore(list(simboli), date)
    Afill = pd.DataFrame(A).ffill().to_numpy()
    giorni = gg.to_numpy("datetime64[D]")
    T, N = len(date), len(simboli)
    rango = np.full((T, N), -1, int)
    valore = np.full((T, N), np.nan)
    mese = date.to_period("M")
    conti = []
    for m in mese.unique():
        righe = np.flatnonzero(mese == m)
        d = date[righe[0]].to_datetime64().astype("datetime64[D]")
        val, mot = valore_di_borsa_mese(d, giorni, Craw, Afill, fatti, simboli, con_cik)
        top = classifica_mese(val, simboli, n)
        rg = np.full(N, -1, int)
        rg[top] = np.arange(len(top))
        rango[righe] = rg
        valore[righe] = val
        c = {"mese": str(m), "giorno_d": str(d), "con_valore": int(np.isfinite(val).sum()), "in_classifica": int(len(top))}
        for mo in MOTIVI:
            c[mo] = int((mot == mo).sum())
        conti.append(c)
    return rango, valore, pd.DataFrame(conti)
