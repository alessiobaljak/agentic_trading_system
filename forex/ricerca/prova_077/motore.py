"""Prova 077: prezzi, spese, interessi e conto. Una coppia alla volta in memoria; i prezzi restano solo qui dentro, mai su file."""
from __future__ import annotations
import gc
from functools import lru_cache
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_077.finestre import BANCHE, CAL, NY

CONTO = 10_000.0
SERE = (CAL + pd.Timedelta(hours=17)).tz_localize(NY).tz_convert("UTC").tz_localize(None).as_unit("ns")
FUSI = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "RBA": "Australia/Sydney",
        "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}


@lru_cache(None)
def annunci() -> np.ndarray:
    b = pd.read_csv(BANCHE)
    return np.sort(np.array([pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(ZoneInfo(FUSI[r.banca])).tz_convert("UTC").tz_localize(None).value
                             for r in b.itertuples()]))


def forte(istanti) -> np.ndarray:
    t = pd.DatetimeIndex(istanti).as_unit("ns").asi8; a = annunci()
    i = np.clip(np.searchsorted(a, t), 1, len(a) - 1)
    return np.minimum(np.abs(t - a[i - 1]), np.abs(a[i] - t)) <= 5 * 60 * 10**9


def leggi(coppia: str):
    d = dati.minuti(coppia)
    return d.index.as_unit("ns").asi8, d["o"].to_numpy(float), d["c"].to_numpy(float)


def trova(idx, o, c, ops: list, riprova: bool):
    """Aggiunge a ogni intenzione gli istanti veri e i prezzi grezzi. Senza prezzo entro 5 minuti la coppia salta; con riprova si prova al cambio dopo."""
    buone, saltate = [], []
    for op in ops:
        for t in [op["entra"]] + (op["cambi"] if riprova else []):
            i = np.searchsorted(idx, t.value)
            if i < len(idx) and idx[i] - t.value <= 5 * 60 * 10**9: break
            saltate.append((op["coppia"], t))
        else:
            continue
        j = np.searchsorted(idx, op["esce"].value)
        if j < len(idx): tx, px = pd.Timestamp(idx[j]), o[j]
        else: tx, px = pd.Timestamp(idx[-1] + 60 * 10**9), c[-1]
        sere = np.flatnonzero((SERE > pd.Timestamp(idx[i])) & (SERE < tx))
        k = np.searchsorted(idx, SERE.asi8[sere]) - 1
        buone.append(dict(op, te=pd.Timestamp(idx[i]), tx=tx, pe=o[i], px=px, sere=sere, ps=c[k], eta=(SERE.asi8[sere] - idx[k]) / 60e9))
    return buone, saltate


def cambi(valute: set, istanti: np.ndarray) -> dict:
    """Dollari per unità di ogni seconda valuta agli istanti chiesti (ultima chiusura di un minuto cominciato prima)."""
    out = {"USD": np.ones(len(istanti))}
    for v in sorted(valute - {"USD"}):
        nome = v + "USD" if v + "USD" in TUTTE else "USD" + v
        idx, _, c = leggi(nome)
        k = np.maximum(np.searchsorted(idx, istanti) - 1, 0)
        out[v] = c[k] if nome.startswith(v) else 1 / c[k]
        del idx, c; gc.collect()
    return out


def prezza(ops: list, moltiplica: float = 1.0, lira: float = 0.0) -> list:
    """Per unità di valore in dollari: guadagno lordo, le spese una per una, il netto, e il valore a ogni sera. ops di una sola coppia."""
    if not ops: return []
    coppia, quota = ops[0]["coppia"], ops[0]["coppia"][3:]
    lati = np.array([o["lato"] for o in ops])
    quando = pd.DatetimeIndex([o["te"] if o["lato"] == 1 else o["tx"] for o in ops])
    f = forte(quando)
    diff = spese.differenza(coppia, quando, f) * moltiplica
    sc = spese.scarto(coppia)
    se = sc * np.where(forte([o["te"] for o in ops]), 3, 1); sx = sc * np.where(forte([o["tx"] for o in ops]), 3, 1)
    for n, o in enumerate(ops):
        lato, pe, px, d = int(lati[n]), o["pe"], o["px"], diff[n]
        qe = o["q_e"]; conv = o["q_x"] / qe
        ed, xd = (pe * (1 + d), px) if lato == 1 else (pe, px * (1 + d))
        E = ed * (1 + lato * se[n]); X = xd * (1 - lato * sx[n])
        lordo = lato * (px / pe - 1) * conv
        con_diff = lato * (xd / ed - 1) * conv
        netto_prezzo = lato * (X / E - 1) * conv
        giorni = CAL[o["sere"]]
        tutto = spese.notte(coppia, giorni, lato) if len(giorni) else np.zeros(0)
        notti = np.where(giorni.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
        m = max(spese.MARGINE.get(coppia[:3], spese.MARGINE_BASE), spese.MARGINE.get(quota, spese.MARGINE_BASE))
        margine = -m / 360 * notti
        tasso = tutto - margine
        if lira and coppia.endswith("TRY") and lato == 1: tutto = tutto - lira / 360 * notti
        cum = np.cumsum(tutto)
        o.update(lordo=lordo, differenza=lordo - con_diff, scarto=con_diff - netto_prezzo, interessi=float(tasso.sum()), margine=float(margine.sum()),
                 netto=netto_prezzo + float(tutto.sum()), forte=bool(f[n]), E=E, conv=conv, notti=int(notti.sum()) if len(giorni) else 0,
                 segni=lato * (o["ps"] / E - 1) * (o["q_s"] / qe) + cum, cum=cum)
    return ops


def metti_cambi(per_coppia: dict) -> None:
    """Aggiunge q_e, q_x, q_s (dollari per unità della seconda valuta) a ogni operazione di tutte le coppie."""
    tutte = [o for ops in per_coppia.values() for o in ops]
    ist = np.unique(np.concatenate([np.array([o["te"].value for o in tutte]), np.array([o["tx"].value for o in tutte]), SERE.asi8]))
    q = cambi({o["coppia"][3:] for o in tutte}, ist)
    for o in tutte:
        v = q[o["coppia"][3:]]
        o["q_e"] = v[np.searchsorted(ist, o["te"].value)]; o["q_x"] = v[np.searchsorted(ist, o["tx"].value)]
        o["q_s"] = v[np.searchsorted(ist, SERE.asi8[o["sere"]])]


def conto(ops: list, quota: float):
    """Conto in ordine di tempo: valore di ogni operazione = quota per il conto quando si apre. Torna serie giornaliera, leva, dollaro netto."""
    ops.sort(key=lambda o: (o["te"], o["coppia"]))
    val = np.zeros(len(CAL)); aperte, chiuso, leva, dollaro, i = [], CONTO, 0.0, 0.0, 0
    while i < len(ops):
        t = ops[i]["te"]; gruppo = [o for o in ops[i:] if o["entra"] == ops[i]["entra"]]
        ancora = []
        for a in aperte:
            if a["tx"] <= t: chiuso += a["netto"] * a["N"]
            else: ancora.append(a)
        aperte = ancora
        E = chiuso
        for a in aperte:
            k = np.searchsorted(SERE.asi8[a["sere"]], t.value) - 1
            if k >= 0: E += a["segni"][k] * a["N"]
        for o in gruppo:
            o["N"] = quota * E; o["conto"] = E
            fine = np.searchsorted(SERE.asi8, o["tx"].value)
            val[o["sere"]] += o["segni"] * o["N"]
            val[fine:] += o["netto"] * o["N"]
        aperte += gruppo; i += len(gruppo)
        lordo = sum(a["N"] for a in aperte) / E
        netto_usd = sum(-a["lato"] * (1 if a["coppia"].endswith("USD") else -1) * a["N"] for a in aperte if "USD" in a["coppia"]) / -1 / E
        leva = max(leva, lordo); dollaro = max(dollaro, abs(netto_usd))
    eq = CONTO + val
    x = pd.Series(eq / np.concatenate([[CONTO], eq[:-1]]) - 1, index=CAL)
    return x, leva, dollaro


def dentro_il_giorno(ops: list):
    """Conto minuto per minuto: perdita peggiore dentro il giorno di scambio rispetto alla sera prima. Una coppia alla volta."""
    griglia = pd.date_range("2016-01-01", "2025-01-01", freq="min").as_unit("ns").asi8
    val = np.zeros(len(griglia))
    for c in sorted({o["coppia"] for o in ops}):
        idx, _, chiusure = leggi(c)
        k = np.maximum(np.searchsorted(idx, griglia, side="right") - 1, 0); p = chiusure[k]; del idx, chiusure, k
        for o in (x for x in ops if x["coppia"] == c):
            a, b = np.searchsorted(griglia, o["te"].value), np.searchsorted(griglia, o["tx"].value)
            conv = np.ones(b - a) if c.endswith("USD") else o["pe"] / p[a:b]
            accr = np.concatenate([[0.0], o["cum"]])[np.searchsorted(SERE.asi8[o["sere"]], griglia[a:b], side="right")]
            val[a:b] += o["N"] * (o["lato"] * (p[a:b] / o["E"] - 1) * conv + accr)
            val[b:] += o["N"] * o["netto"]
        del p; gc.collect()
    eq = CONTO + val
    pos = np.searchsorted(SERE.asi8, griglia, side="right")
    sera = np.searchsorted(griglia, SERE.asi8) - 1
    prima = np.concatenate([[CONTO], eq[sera]])[np.minimum(pos, len(SERE))]
    r = eq / prima - 1; i = int(np.argmin(r))
    return float(r[i]), str(pd.Timestamp(griglia[i]).date())
