"""Prova 034: segnale e operazioni, coppia per coppia (regole in REGOLE.md, letture in AMBIGUITA.md).

  python3 -m forex.ricerca.prova_034.motore [coppie...]    scrive forex/ricerca/dati/p034/op_<coppia>.parquet e minuti/conteggi"""
from __future__ import annotations
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

QUI = Path(__file__).parent
FUORI = QUI.parent / "dati" / "p034"
VERSIONI = {"V1": (60, 50, .00025), "V2": (250, 200, .00025), "V3": (60, 50, .00040)}
SOGLIA_T = 2.5
GIORNI = pd.bdate_range("2015-01-01", "2024-12-31")
BANCHE = {"BCE": ("Europe/Berlin", "EUR"), "BOE": ("Europe/London", "GBP"), "BOJ": ("Asia/Tokyo", "JPY"), "FED": ("America/New_York", "USD"),
          "NORGES": ("Europe/Oslo", "NOK"), "RBA": ("Australia/Sydney", "AUD"), "RIKSBANK": ("Europe/Stockholm", "SEK"), "SNB": ("Europe/Zurich", "CHF")}
US = "us"                                   # unità di tempo di tutti gli istanti interni


def ns(i) -> np.ndarray:
    return pd.DatetimeIndex(i).as_unit(US).asi8


def carica(coppia: str) -> pd.DataFrame:
    return dati.minuti(coppia, range(2015, 2025))


def rendimenti(m: pd.DataFrame) -> pd.DataFrame:
    """Matrice giorni di lavoro x ora di Londra; NaN se mancano i minuti o l'ora è esclusa."""
    lon = m.index.tz_localize("UTC").tz_convert("Europe/London").tz_localize(None)
    tieni = (lon.minute >= 5) & (lon.minute < 55)
    d = pd.DataFrame({"g": lon.normalize()[tieni], "h": lon.hour[tieni], "o": m["o"].to_numpy()[tieni], "c": m["c"].to_numpy()[tieni]})
    a = d.groupby(["g", "h"]).agg(o=("o", "first"), c=("c", "last"), n=("c", "size"))
    r = (a["c"] / a["o"] - 1)[a["n"] >= 15].unstack("h")
    return r.reindex(index=GIORNI, columns=range(24)).mask(escluse())


@lru_cache(None)
def _escluse() -> np.ndarray:
    out = np.zeros((len(GIORNI), 24), bool)
    for h in range(24):
        t = (GIORNI + pd.Timedelta(hours=h)).tz_localize("Europe/London", ambiguous=True, nonexistent="shift_forward")
        out[:, h] = np.isin(t.tz_convert("America/New_York").hour, [16, 17, 18])
    return out


def escluse() -> pd.DataFrame:
    return pd.DataFrame(_escluse(), index=GIORNI, columns=range(24))


def segnale(r: pd.DataFrame, n: int, minimo: int):
    """m e verso dell'ora accesa (0 spenta) per ogni giorno, solo con le righe prima."""
    p = r.shift(1).rolling(n, min_periods=minimo)
    m, s, k = p.mean(), p.std(ddof=1), r.shift(1).rolling(n, min_periods=1).count()
    t = m / (s / np.sqrt(k))
    acceso = (t.abs() >= SOGLIA_T) & (s > 0) & (k >= minimo) & ~escluse().loc[r.index]
    verso = np.sign(m).where(acceso, 0).fillna(0)
    return m, verso


def blocchi(m: pd.DataFrame, verso: pd.DataFrame, k: float) -> list:
    """(giorno, prima ora, ultima ora, verso, somma delle medie)"""
    mv, vv, out = m.to_numpy(), verso.to_numpy().astype(int), []
    for i in np.flatnonzero(vv.any(axis=1) & (verso.index >= "2016-01-01")):
        h = 0
        while h < 24:
            if vv[i, h] == 0: h += 1; continue
            j = h
            while j + 1 < 24 and vv[i, j + 1] == vv[i, h]: j += 1
            s = float(mv[i, h:j + 1].sum())
            if abs(s) >= k: out.append((verso.index[i], h, j, int(vv[i, h]), s))
            h = j + 1
    return out


@lru_cache(None)
def finestre(valute: tuple) -> np.ndarray:
    """Inizi (UTC) delle finestre di 5 minuti con la spesa per 3."""
    giorni = pd.date_range("2015-01-01", "2025-01-10")
    def orari(g, ore, minuti, zona):
        return (g + pd.Timedelta(hours=ore, minutes=minuti)).tz_localize(zona).tz_convert("UTC").tz_localize(None)
    liste = [orari(giorni, h, mi, "America/New_York") for h, mi in ((8, 30), (10, 0), (14, 0))]
    liste += [orari(giorni[giorni.year >= 2020], 7, 0, "Europe/London"), orari(giorni[giorni.year < 2020], 9, 30, "Europe/London"),
              orari(giorni, 12, 0, "Europe/London"), orari(giorni[giorni <= "2022-06-30"], 13, 45, "Europe/Berlin"),
              orari(giorni[giorni >= "2022-07-01"], 14, 15, "Europe/Berlin")]
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    for banca, (zona, valuta) in BANCHE.items():
        if valuta in valute:
            x = b[b["banca"] == banca]
            liste.append(pd.DatetimeIndex(pd.to_datetime(x["data"] + " " + x["ora_locale"])).tz_localize(zona).tz_convert("UTC").tz_localize(None))
    return np.sort(np.concatenate([ns(l) for l in liste]))


def notizie(coppia: str, t) -> np.ndarray:
    """3 se l'istante cade nei 5 minuti che cominciano a una notizia, 1 altrimenti."""
    f, x = finestre((coppia[:3], coppia[3:])), ns(t)
    i = np.searchsorted(f, x, side="right") - 1
    return np.where((i >= 0) & (x - f[np.maximum(i, 0)] < 300_000_000), 3.0, 1.0)


def giorno_scambio(t) -> pd.DatetimeIndex:
    ny = pd.DatetimeIndex(t).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    return (ny + pd.Timedelta(hours=7)).normalize()


def cambio_prima(coppia: str):
    """Dollari per unità della seconda valuta, noti il giorno di scambio prima."""
    v = coppia[3:]
    if v == "USD": return None
    nome = v + "USD" if v + "USD" in TUTTE else "USD" + v
    m = dati.minuti(nome, range(2015, 2025))
    g = m["c"].groupby(giorno_scambio(m.index)).last()
    return g if v + "USD" in TUTTE else 1 / g


def operazioni(coppia: str, m: pd.DataFrame, lista: list, cambio) -> tuple[pd.DataFrame, int]:
    if not lista: return pd.DataFrame(), 0
    g = pd.DatetimeIndex([b[0] for b in lista])
    def utc(ore, minuto):
        t = g + pd.to_timedelta(ore, unit="h") + pd.Timedelta(minutes=minuto)
        return t.tz_localize("Europe/London", ambiguous=True, nonexistent="shift_forward").tz_convert("UTC").tz_localize(None)
    t_in, t_out = ns(utc([b[1] for b in lista], 5)), ns(utc([b[2] for b in lista], 55))
    idx, o = ns(m.index), m["o"].to_numpy()
    i = np.searchsorted(idx, t_in); valido = (i < len(idx)) & (idx[np.minimum(i, len(idx) - 1)] - t_in <= 300_000_000)
    j = np.searchsorted(idx, t_out); finiti = j >= len(idx); j = np.minimum(j, len(idx) - 1)
    saltati = int((~valido).sum()); k = np.flatnonzero(valido)
    d = pd.DataFrame({"coppia": coppia, "giorno_londra": g[k], "h1": [lista[x][1] for x in k], "h2": [lista[x][2] for x in k],
                      "lato": [lista[x][3] for x in k], "entrata": m.index[i[k]], "uscita": m.index[j[k]], "i": i[k], "j": j[k]})
    pe = o[d["i"]]; pu = np.where(finiti[k], m["c"].to_numpy()[d["j"]], o[d["j"]]); lato = d["lato"].to_numpy()
    n_in, n_out = notizie(coppia, d["entrata"]), notizie(coppia, d["uscita"])
    s = spese.scarto(coppia)
    compra = np.where(lato > 0, d["entrata"].to_numpy(), d["uscita"].to_numpy())
    dif = spese.differenza(coppia, pd.DatetimeIndex(compra)) * np.where(lato > 0, n_in, n_out)
    ge, gu = giorno_scambio(d["entrata"]), giorno_scambio(d["uscita"])
    if cambio is None: cambi = np.ones(len(d))
    else:
        def prima(x): return cambio.to_numpy()[np.maximum(cambio.index.searchsorted(x) - 1, 0)]
        cambi = prima(gu) / prima(ge)
    def netto(mult):
        a = dif * mult
        e = pe * np.where(lato > 0, (1 + a) * (1 + s * n_in), 1 - s * n_in)
        u = pu * np.where(lato > 0, 1 - s * n_out, (1 + a) * (1 + s * n_out))
        return lato * (u / e - 1) * cambi, e
    d["lordo"] = lato * (pu / pe - 1) * cambi
    d["netto_prezzi"], d["prezzo_entrata_netto"] = netto(1.0)
    d["netto_prezzi_doppia"], _ = netto(2.0)
    d["fattore_cambio"] = cambi
    d["dif"], d["scarto_tot"] = dif, s * (n_in + n_out)
    inter, lira, righe = np.zeros(len(d)), np.zeros(len(d)), []
    for x in np.flatnonzero(np.asarray(gu > ge)):
        giorni = pd.bdate_range(ge[x], gu[x] - pd.Timedelta(days=1))
        if not len(giorni): continue
        q = spese.notte(coppia, giorni, int(lato[x]))
        inter[x] = q.sum()
        if coppia in ("USDTRY", "EURTRY") and lato[x] > 0:
            notti = np.where(giorni.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
            lira[x] = -0.20 / 360 * notti.sum()
        righe.append(x)
    d["notte"], d["lira_extra"] = inter, lira
    d["giorno_uscita"] = gu
    d["spesa_media"] = d["lordo"] - d["netto_prezzi"]
    return d, saltati


def lavora(coppia: str) -> str:
    m = carica(coppia); r = rendimenti(m); cambio = cambio_prima(coppia); conta = []
    tutte = []
    for nome, (n, minimo, k) in VERSIONI.items():
        medie, verso = segnale(r, n, minimo); lista = blocchi(medie, verso, k)
        d, saltati = operazioni(coppia, m, lista, cambio)
        for a in range(2016, 2025):
            conta.append((coppia, nome, a, sum(1 for b in lista if b[0].year == a)))
        conta.append((coppia, nome, 0, saltati))
        if len(d): d.insert(0, "versione", nome); tutte.append(d)
    FUORI.mkdir(parents=True, exist_ok=True)
    if tutte: pd.concat(tutte).to_parquet(FUORI / f"op_{coppia}.parquet")
    pd.DataFrame(conta, columns=["coppia", "versione", "anno", "n"]).to_csv(FUORI / f"conta_{coppia}.csv", index=False)
    return coppia


if __name__ == "__main__":
    with Pool(2) as p:
        for c in p.imap_unordered(lavora, sys.argv[1:] or TUTTE): print(c, end=" ", flush=True)
