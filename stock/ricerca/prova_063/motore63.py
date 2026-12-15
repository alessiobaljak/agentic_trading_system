"""Prova 63: le funzioni della prova (segnali dai bilanci, beta, simulazione di una coorte di 12 mesi). Regole: REGOLE.md; letture: VERIFICA.md.
Tutto e' puro (nessun accesso a file) per poterlo provare con i test. Le date di decisione sono il 1° maggio; i dati contabili si usano solo
se depositati (data `filed`) entro il 30 aprile."""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

COMM = 0.0005          # commissione per lato sulle azioni
SCARTO = 0.0010        # scarto di prezzo per lato (azioni fuori dalle prime 500)
COSTO_AZ = COMM + SCARTO
COSTO_SPY = 0.0001     # SPY: per lato (commissione e scarto insieme, come le altre prove)
TASSA_SEC = 0.0000206  # sul valore venduto (come prova_018.fabbrica)
TETTO_PESO = 0.03
MAX_VECCHIO = 460      # giorni: l'ultimo bilancio deve finire al piu' 15 mesi prima della decisione
OPERATIVO, INTERESSI, CASSA = "OperatingIncomeLoss", "InterestExpense", "NetCashProvidedByUsedInOperatingActivities"


def carica_fatti(f: Path) -> dict:
    with gzip.open(f, "rt") as g:
        return json.load(g)


def serie_annuale(righe: list, concetto: str, taglio: pd.Timestamp) -> dict:
    """{fine periodo: (valore, data di deposito)} dei soli periodi annuali (350-380 giorni) del modulo 10-K, depositati entro `taglio`
    (compreso). Per lo stesso periodo vale il primo deposito."""
    t = taglio.strftime("%Y-%m-%d")
    out: dict = {}
    for c, s, e, v, f in righe:
        if c != concetto or not s or f > t:
            continue
        ee, ss = pd.Timestamp(e), pd.Timestamp(s)
        if not 350 <= (ee - ss).days <= 380:
            continue
        if ee not in out or f < out[ee][1]:
            out[ee] = (v, f)
    return out


def copertura(righe: list, taglio: pd.Timestamp, anni: int):
    """Rapporti C_a = utile operativo / interessi per gli ultimi `anni` anni fiscali (dal piu' recente), con le loro fini di periodo.
    None se: un anno manca, l'utile operativo manca, gli interessi sono mancanti o non positivi (nulli: non calcolabile), il bilancio piu'
    recente e' piu' vecchio di 460 giorni."""
    oi, ie = serie_annuale(righe, OPERATIVO, taglio), serie_annuale(righe, INTERESSI, taglio)
    if not oi:
        return None
    fini = [max(oi)]
    if (taglio - fini[0]).days > MAX_VECCHIO:
        return None
    while len(fini) < anni:
        prima = [e for e in oi if 335 <= (fini[-1] - e).days <= 395]
        if not prima:
            return None
        fini.append(max(prima))
    c = []
    for e in fini:
        if e not in ie or not ie[e][0] > 0:
            return None
        c.append(oi[e][0] / ie[e][0])
    return c, fini


def cassa_ultimo_anno(righe: list, taglio: pd.Timestamp, fine: pd.Timestamp):
    s = serie_annuale(righe, CASSA, taglio)
    return s[fine][0] if fine in s else None


def eta_anni(eta: list, taglio: pd.Timestamp):
    """Anni fra il primo fatto presente in EDGAR (periodo piu' antico fra i fatti depositati entro `taglio`) e `taglio`."""
    t = taglio.strftime("%Y-%m-%d")
    p = [x[1] for x in eta if x[0] <= t]
    return None if not p else (taglio - pd.Timestamp(min(p))).days / 365.25


def azioni_copertina(az: list, taglio: pd.Timestamp):
    """Valore di copertina dell'ultimo deposito entro `taglio` (se piu' valori lo stesso giorno, il piu' grande); None se piu' vecchio di 460 giorni."""
    t = taglio.strftime("%Y-%m-%d")
    ok = [x for x in az if x[2] <= t]
    if not ok:
        return None
    ultimo = max(x[2] for x in ok)
    if (taglio - pd.Timestamp(ultimo)).days > MAX_VECCHIO:
        return None
    return float(max(x[1] for x in ok if x[2] == ultimo))


def beta_clip(r_titolo: np.ndarray, r_spy: np.ndarray, minimo: int = 60) -> float:
    """Beta sugli ultimi 252 giorni (rendimenti giornalieri gia' tagliati al giorno di decisione), tagliato fra 0,5 e 2.
    Meno di `minimo` giorni in comune: 1 (copertura in dollari)."""
    ok = np.isfinite(r_titolo) & np.isfinite(r_spy)
    if ok.sum() < minimo or np.var(r_spy[ok]) <= 0:
        return 1.0
    b = np.cov(r_titolo[ok], r_spy[ok])[0, 1] / np.var(r_spy[ok], ddof=1)
    return float(min(2.0, max(0.5, b)))


def pesi_uguali(n: int) -> float:
    """Peso di ogni titolo: uguale, al massimo 3% del capitale (il totale puo' essere sotto il 100%)."""
    return 0.0 if n == 0 else min(1.0 / n, TETTO_PESO)


def giorni_entrata_uscita(cal: pd.DatetimeIndex, anno: int, fine: pd.Timestamp):
    """Entrata: primo giorno di borsa strettamente dopo il 1° maggio dell'anno. Uscita: primo giorno di borsa strettamente dopo il 30 aprile
    dell'anno dopo (cioe' dal 1° maggio compreso), oppure l'ultimo giorno disponibile (taglio del periodo di sviluppo): tronca=True."""
    t0 = cal[cal > pd.Timestamp(anno, 5, 1)][0]
    dopo = cal[cal > pd.Timestamp(anno + 1, 4, 30)]
    if len(dopo) and dopo[0] <= fine:
        return t0, dopo[0], False
    return t0, cal[cal <= fine][-1], True


def simula_coorte(cal: pd.DatetimeIndex, O: np.ndarray, C: np.ndarray, t0: pd.Timestamp, tX: pd.Timestamp, tronca: bool, gambe: list,
                  ultimo_giorno: np.ndarray, prestito: float, lato_cassa: int = -1) -> pd.DataFrame:
    """Una coorte. `O`, `C`: aperture e chiusure (aggiustate, T x N) con le colonne delle gambe; `gambe`: lista di (colonna, peso, +1 lungo / -1 corto,
    costo per lato). Peso = valore a mercato all'entrata in frazione del capitale. Ordini all'apertura di t0; chiusura all'apertura di tX
    (se `tronca`, alla chiusura di tX). Costi: sul valore per lato (+ tassa SEC sul venduto, cioe' all'entrata per i corti e all'uscita per i lunghi);
    prestito: `prestito` l'anno, sul VALORE VENDUTO (peso all'entrata), ogni giorno di calendario, finche' il titolo ha prezzi.
    Ritorna per giorno: pnl (lordo di costi), costi, prestito, investito (somma dei pesi delle gambe di lato `lato_cassa`: -1 = corto delle
    zombie, +1 = paniere comprato; vale dal secondo giorno, cioe' tenuto alla chiusura di ieri; il resto del capitale e' in contanti)."""
    i0, iX = cal.get_loc(t0), cal.get_loc(tX)
    giorni = cal[i0:iX + 1]
    n = len(giorni)
    pnl, costi, prest = np.zeros(n), np.zeros(n), np.zeros(n)
    corto = np.zeros(n)
    cal_gg = np.r_[0, np.diff(giorni.values).astype("timedelta64[D]").astype(int)]
    for col, w, segno, cl in gambe:
        P0 = O[i0, col]
        if not np.isfinite(P0) or P0 <= 0 or w <= 0:
            continue
        q = w / P0
        c = pd.Series(C[i0:iX + 1, col]).ffill().to_numpy()
        c[0] = c[0] if np.isfinite(c[0]) else P0
        marchi = c.copy()
        if not tronca and np.isfinite(O[iX, col]):
            marchi[-1] = O[iX, col]
        prec = np.r_[P0, marchi[:-1]]
        pnl += segno * q * (marchi - prec)
        costi[0] += cl * w + (TASSA_SEC * w if segno < 0 else 0.0)
        val_uscita = q * marchi[-1]
        costi[-1] += cl * val_uscita + (TASSA_SEC * val_uscita if segno > 0 else 0.0)
        if segno < 0:
            vivo = (giorni <= pd.Timestamp(cal[int(ultimo_giorno[col])])).astype(float)    # il titolo ha ancora prezzi
            vivo_ieri = np.r_[0.0, vivo[:-1]]
            prest += prestito / 365.0 * cal_gg * vivo_ieri * w
        if segno == lato_cassa:
            corto += np.r_[0.0, np.full(n - 1, w)]
    return pd.DataFrame({"pnl": pnl, "costi": costi, "prestito": prest, "corto": corto}, index=giorni)
