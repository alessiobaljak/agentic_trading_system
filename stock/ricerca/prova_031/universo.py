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
SOGLIA_VALORE = 3.5e12        # correzione di REGOLE.md: oltre 3.500 miliardi il fatto si scarta
SOGLIA_RAPPORTO = 5.0         # e se le azioni (senza frazionamenti) differiscono piu' di 5 volte dalla mediana degli ultimi 3 fatti validi
TIPI = ("dei", "CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic")   # ordine (a), (b), (c)
NOMI_TIPO = {"EntityCommonStockSharesOutstanding": 0, "CommonStockSharesOutstanding": 1, "WeightedAverageNumberOfSharesOutstandingBasic": 2}


def fatti_azioni(simbolo_cik: dict, simboli) -> dict:
    """simbolo -> lista di 3 serie (una per concetto, nell'ordine (a), (b), (c)); ogni serie = (depositi np.datetime64[D] ordinati, azioni).
    (a) somma delle classi di uno stesso deposito (accn, data di riferimento); (b) e (c) il valore del periodo piu' recente del deposito
    (a parita' di fine, (b): il valore piu' alto; (c): inizio piu' recente cioe' il trimestre). Un deposito per giorno: l'ultimo per riferimento."""
    out = {}
    for s in simboli:
        c = simbolo_cik.get(s)
        f = DATI / "p31_sec" / f"azioni_{int(c):010d}.json.gz" if c is not None else None
        if f is None or not f.exists():
            continue
        with gzip.open(f, "rt") as fh:
            ft = pd.DataFrame(json.load(fh), columns=["c", "end", "val", "filed", "form", "accn", "start"])
        ft = ft[ft["val"].astype(float) > 0]
        if ft.empty:
            continue
        ft = ft.assign(val=ft["val"].astype(float), t=ft["c"].map(NOMI_TIPO))
        serie = []
        for t in range(3):
            x = ft[ft["t"] == t]
            if x.empty:
                serie.append((np.array([], "datetime64[D]"), np.array([], float)))
                continue
            if t == 0:
                g = x.groupby(["accn", "end"], as_index=False).agg(val=("val", "sum"), filed=("filed", "min"))
            else:
                x = x.sort_values(["accn", "end", "start", "val"])
                g = x[x["end"] == x.groupby("accn")["end"].transform("max")]
                g = g.sort_values(["accn", "start", "val"]).groupby("accn", as_index=False).tail(1)[["accn", "end", "val", "filed"]]
            g = g.sort_values(["filed", "end", "val"]).drop_duplicates("filed", keep="last")
            serie.append((g["filed"].to_numpy("datetime64[D]"), g["val"].to_numpy(float)))
        out[s] = serie
    return out


def validita_fatti(serie, Afill_col: np.ndarray, giorni) -> tuple[list, int]:
    """Per ogni serie, array bool dei fatti validi in ordine di deposito: un fatto e' scartato se le azioni, riportate alle unita' di oggi con
    a(f) (i frazionamenti si elidono), differiscono di piu' di 5 volte dalla mediana degli ultimi 3 fatti validi. Restituisce anche il numero degli scartati."""
    tutti, scartati = [], 0
    for filed, az in serie:
        ok = np.ones(len(filed), bool)
        validi = []
        for k in range(len(filed)):
            i_f = int(np.searchsorted(giorni, filed[k], side="left")) - 1
            a_f = Afill_col[i_f] if i_f >= 0 else np.nan
            if not (np.isfinite(a_f) and a_f > 0):
                continue            # prima dell'inizio dei prezzi (4/1/2016) non si sa riportare le azioni alle unita' di oggi: valido, ma fuori dal confronto
            adj = az[k] / a_f
            if validi:
                med = float(np.median(validi[-3:]))
                if adj > SOGLIA_RAPPORTO * med or adj < med / SOGLIA_RAPPORTO:
                    ok[k] = False
                    scartati += 1
                    continue
            validi.append(adj)
        tutti.append(ok)
    return tutti, scartati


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
def valore_di_borsa_mese(d, giorni, Craw, Afill, fatti: dict, simboli, con_cik: set, validi: dict | None = None):
    """Valore di borsa di ogni simbolo al giorno d (np.datetime64 D). `fatti[s]` = lista di serie (a), (b), (c) come da `fatti_azioni`;
    `validi[s]` = lista di array bool (se manca, tutti validi). Restituisce (valore con NaN dove escluso, motivo, n. di fatti scartati
    per valore oltre 3.500 miliardi in questo mese)."""
    N = len(simboli)
    val = np.full(N, np.nan)
    mot = np.array([""] * N, dtype=object)
    n_mc = 0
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
        a_d = Afill[i_d, j]
        trovato, vecchio = False, False
        for t, (filed, azioni) in enumerate(fatti.get(s, [])):
            ok = validi[s][t] if validi is not None else np.ones(len(filed), bool)
            k = int(np.searchsorted(filed, d, side="left")) - 1     # ultimo deposito strettamente prima di d
            while k >= 0:
                if not ok[k]:
                    k -= 1
                    continue
                f = filed[k]
                if (d - f) > np.timedelta64(VALIDITA_FATTO, "D"):
                    vecchio = True
                    break
                i_f = int(np.searchsorted(giorni, f, side="left")) - 1   # ultimo giorno con dato strettamente prima di f
                a_f = Afill[i_f, j] if i_f >= 0 else np.nan
                if not (np.isfinite(a_f) and np.isfinite(a_d) and a_d > 0):
                    mot[j] = "senza_fattore_frazionamento"
                    trovato = True
                    break
                v = azioni[k] * (a_d / a_f) * p                      # solo i frazionamenti fra f e d
                if v > SOGLIA_VALORE:
                    n_mc += 1
                    k -= 1
                    continue
                val[j] = v
                trovato = True
                break
            if trovato:
                break
        if not trovato:
            mot[j] = "fatto_vecchio" if vecchio else "senza_fatto"
    return val, mot, n_mc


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
    col = {s: j for j, s in enumerate(simboli)}
    validi, scartati_tot, elenco = {}, 0, []
    for s, serie in fatti.items():
        v, nsc = validita_fatti(serie, Afill[:, col[s]], giorni)
        validi[s] = v
        scartati_tot += nsc
        if nsc:
            elenco.append((s, nsc))
    T, N = len(date), len(simboli)
    rango = np.full((T, N), -1, int)
    valore = np.full((T, N), np.nan)
    mese = date.to_period("M")
    conti = []
    for m in mese.unique():
        righe = np.flatnonzero(mese == m)
        d = date[righe[0]].to_datetime64().astype("datetime64[D]")
        val, mot, n_mc = valore_di_borsa_mese(d, giorni, Craw, Afill, fatti, simboli, con_cik, validi)
        top = classifica_mese(val, simboli, n)
        rg = np.full(N, -1, int)
        rg[top] = np.arange(len(top))
        rango[righe] = rg
        valore[righe] = val
        c = {"mese": str(m), "giorno_d": str(d), "con_valore": int(np.isfinite(val).sum()), "in_classifica": int(len(top)), "scartati_per_valore": n_mc}
        for mo in MOTIVI:
            c[mo] = int((mot == mo).sum())
        conti.append(c)
    return rango, valore, pd.DataFrame(conti), {"fatti_scartati_rapporto": scartati_tot, "elenco": sorted(elenco, key=lambda x: -x[1])}
