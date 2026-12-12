"""Prova 26: i segnali del momento del comunicato degli utili (regole: REGOLE.md; letture chiuse in VERIFICA.md).
Usa gli 8-K con voce 2.02 gia' in casa (prova 22, solo lettura) e le funzioni della 22 senza modificarle. Nessun valore compare prima dell'accettazione."""
from __future__ import annotations

import gzip
import json

import numpy as np
import pandas as pd

from stock.ricerca.prova_022 import segnali22 as s22

FINE = np.datetime64("2024-12-31", "D")
GAP_MIN = 20          # giorni di calendario fra due reazioni tenute
FINESTRA = 30         # +-30 giorni attorno a r - 364
VALIDITA = 63         # righe di borsa dalla chiusura di r (classifiche)


def comunicati(sub: list) -> list[dict]:
    """Comunicati 2.02 (solo 8-K, non 8-K/A) ripuliti: giorno di reazione g, venerdi' (ora di New York), sera (dopo le 16), data di accettazione.
    Se due reazioni cadono a meno di 20 giorni si tiene la prima (catena, dal piu' vecchio)."""
    lst = []
    for modulo, items, filed, acc, num in sub:
        if modulo != "8-K" or "2.02" not in items.split(",") or filed > "2024-12-31":
            continue
        t = pd.Timestamp(acc)
        t = (t.tz_localize("UTC") if t.tzinfo is None else t).tz_convert("America/New_York")
        g = s22.data_reazione(acc, filed)
        lst.append({"g": g, "venerdi": t.weekday() == 4, "sera": (t.hour, t.minute) >= (16, 0), "acc": np.datetime64(t.date(), "D")})
    lst.sort(key=lambda e: (e["g"], e["acc"]))
    out = []
    for e in lst:
        if out and (e["g"] - out[-1]["g"]).astype(int) < GAP_MIN:
            continue
        out.append(e)
    return out


def ritardo_anno(lst: list[dict], i: int) -> float | None:
    """(g - g dell'anno prima) - 364; l'anno prima = il comunicato precedente piu' vicino a g - 364 entro +-30 giorni (a parita' il piu' recente)."""
    g = lst[i]["g"]
    bersaglio = g - np.timedelta64(364, "D")
    mig = None
    for k in range(i - 1, -1, -1):
        d = abs((lst[k]["g"] - bersaglio).astype(int))
        if d > FINESTRA and lst[k]["g"] < bersaglio:
            break
        if d <= FINESTRA and (mig is None or d < mig[0]):
            mig = (d, k)
    if mig is None:
        return None
    return float((g - lst[mig[1]]["g"]).astype(int) - 364)


def _anno(g) -> int:
    return int(str(g.astype("datetime64[Y]")))


def _doy(g) -> int:
    return int((g - g.astype("datetime64[Y]").astype("datetime64[D]")).astype(int))


def ritardo_media(lst: list[dict], i: int) -> float | None:
    """Giorno dell'anno di g meno la media dei giorni dell'anno dei 3 stessi comunicati (stesso numero d'ordine nell'anno solare) degli anni prima;
    nessun segnale se uno manca o dista piu' di 30 giorni."""
    a = _anno(lst[i]["g"])
    ordine = sum(1 for e in lst[:i + 1] if _anno(e["g"]) == a)
    doys = []
    for dy in (1, 2, 3):
        anno_k = [e for e in lst if _anno(e["g"]) == a - dy]
        if len(anno_k) < ordine:
            return None
        doys.append(_doy(anno_k[ordine - 1]["g"]))
    d0 = _doy(lst[i]["g"])
    if any(abs(d - d0) > FINESTRA for d in doys):
        return None
    return float(d0 - np.mean(doys))


def costruisci(dati: dict, pann) -> dict:
    """Matrici dei segnali. Restituisce:
      anno, media: T x N (valore = ritardo, per 63 righe dalla riga di r);
      start: dict sigla -> lista (riga, j) delle righe di reazione per IN_RITARDO, IN_ANTICIPO, VENERDI, VENERDI_SERA;
      n_comunicati: comunicati tenuti dentro il pannello."""
    date = pann.date.to_numpy("datetime64[D]")
    evA, evM = s22.Eventi(pann), s22.Eventi(pann)
    start = {k: [] for k in ("IN_RITARDO", "IN_ANTICIPO", "VENERDI", "VENERDI_SERA")}
    n = 0
    for j, (sub, _) in dati.items():
        lst = comunicati(sub)
        for i, e in enumerate(lst):
            g = e["g"]
            if g < date[0] or g > date[-1]:
                continue
            r = int(np.searchsorted(date, g, side="left"))
            if r >= len(date):
                continue
            n += 1
            assert date[r] >= e["acc"], "il segnale entra prima dell'accettazione"
            ra = ritardo_anno(lst, i)
            if ra is not None:
                evA.aggiungi_riga(j, r, VALIDITA, ra, e["acc"])
                if ra >= 7:
                    start["IN_RITARDO"].append((r, j))
                if ra <= -7:
                    start["IN_ANTICIPO"].append((r, j))
            rm = ritardo_media(lst, i)
            if rm is not None:
                evM.aggiungi_riga(j, r, VALIDITA, rm, e["acc"])
            if e["venerdi"]:
                start["VENERDI"].append((r, j))
                if e["sera"]:
                    start["VENERDI_SERA"].append((r, j))
    MA, MM = evA.matrice(), evM.matrice()
    s22.controlla_deposito(evA, MA, n=1500, seme=26)
    s22.controlla_deposito(evM, MM, n=1500, seme=26)
    return {"RITARDO_ANNO": MA, "RITARDO_MEDIA": MM, "start": start, "n_comunicati": n}


def attivi(start: list, H: int, pann) -> np.ndarray:
    """Matrice bool T x N: titolo con evento attivo alla chiusura di t = righe r .. r+H-1 (entrata alla chiusura di r)."""
    A = np.zeros(pann.C.shape, bool)
    for r, j in start:
        A[r:min(pann.T, r + H), j] = True
    return A
