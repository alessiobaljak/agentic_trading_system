"""Prova 044: candele, griglia, segnali sulla griglia, passi di esecuzione e loro spese. Un file per coppia e durata in dati/p044/.

python3 -m forex.ricerca.prova_044.base [COPPIA ...]      (senza nomi: tutte le 48, due processi insieme)"""
from __future__ import annotations
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_044 import segnali as sg

QUI = Path(__file__).parent
TMP = QUI.parent / "dati" / "p044"
GRUPPO28 = [c for c in TUTTE if c in PRINCIPALI + INCROCI]
ALTRE20 = [c for c in TUTTE if c not in GRUPPO28]
ORDINE = GRUPPO28 + ALTRE20
DURATE = ["1h", "4h", "1g"]
PER_SETTIMANA = {"1h": 115, "4h": 30, "1g": 5}
LUNEDI = pd.Timestamp("2016-01-04")
SETTIMANE = (pd.Timestamp("2024-12-30") - LUNEDI).days // 7 + 1
NY = "America/New_York"
FUSI = {"FED": ("USD", NY), "BCE": ("EUR", "Europe/Berlin"), "BOE": ("GBP", "Europe/London"), "BOJ": ("JPY", "Asia/Tokyo"),
        "RBA": ("AUD", "Australia/Sydney"), "SNB": ("CHF", "Europe/Zurich"), "RIKSBANK": ("SEK", "Europe/Stockholm"), "NORGES": ("NOK", "Europe/Oslo")}


def ns(x) -> np.ndarray:
    return pd.DatetimeIndex(x).as_unit("ns").asi8


def minuti_ny(coppia: str, fino=None):
    """Minuti 2014-2024 senza la fascia 16:55-18:00 di New York. `fino`: tronca (controllo sul futuro)."""
    d = dati.minuti(coppia, anni=range(2014, 2025))
    if fino is not None: d = d[d.index < pd.Timestamp(fino)]
    u = d.index.tz_localize("UTC"); ny = u.tz_convert(NY).tz_localize(None); m = ny.hour * 60 + ny.minute
    tieni = ~((m >= 16 * 60 + 55) & (m < 18 * 60))
    return d[tieni], ny[tieni]


def candele(d, ny, durata: str) -> pd.DataFrame:
    """Candele valide: o h l c, td = giorno di scambio, k = posto nel giorno, fine = fine prevista (New York)."""
    td = (ny + pd.Timedelta(hours=7)).normalize(); ora = (ny.hour.to_numpy() - 17) % 24
    k = ora if durata == "1h" else ora // 4 if durata == "4h" else np.zeros(len(ora), int)
    chiave = ((td - pd.Timestamp("2000-01-01")).days.to_numpy()) * 100 + k
    taglio = np.flatnonzero(np.r_[True, chiave[1:] != chiave[:-1]]); ultimo = np.r_[taglio[1:], len(chiave)]
    o, h, l, c = (d[x].to_numpy(float) for x in "ohlc")
    out = pd.DataFrame({"o": o[taglio], "h": np.maximum.reduceat(h, taglio), "l": np.minimum.reduceat(l, taglio), "c": c[ultimo - 1],
                        "n": ultimo - taglio, "td": td[taglio], "k": k[taglio]})
    minimo = np.full(len(out), 15) if durata == "1h" else np.where(out["k"] == 0, 45, 60) if durata == "4h" else np.full(len(out), 345)
    out = out[(out["n"] >= minimo) & (out["td"].dt.dayofweek < 5)].reset_index(drop=True)
    ore = out["k"] + 1 if durata == "1h" else 4 * (out["k"] + 1) if durata == "4h" else pd.Series(24, index=out.index)
    out["fine"] = out["td"] - pd.Timedelta(hours=7) + pd.to_timedelta(ore, unit="h")
    return out


def settimanali(g: pd.DataFrame) -> pd.DataFrame:
    sett = g["td"] - pd.to_timedelta(g["td"].dt.dayofweek, unit="D")
    w = g.groupby(sett).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
    w["fine"] = w.index + pd.Timedelta(days=4, hours=17)
    return w.reset_index(drop=True)


def segnali_candele(d, ny) -> dict:
    """Per durata: candele e matrice (78, candele) di segnali, tendenze lunghe e filtri, tutti noti alla chiusura."""
    c = {p: candele(d, ny, p) for p in DURATE}
    lunghe = {"1h": c["4h"], "4h": c["1g"], "1g": settimanali(c["1g"])}
    out = {}
    for p in DURATE:
        x = c[p]; L = sg.lunghe(lunghe[p]); j = np.searchsorted(ns(lunghe[p]["fine"]), ns(x["fine"]), side="right") - 1
        L = np.where(j >= 0, L[:, np.clip(j, 0, None)], 0)
        out[p] = (x, np.vstack([sg.segnali(x), L, sg.filtri(x)]).astype(np.int8))
    return out


def posto(x: pd.DataFrame, durata: str) -> np.ndarray:
    giorni = (x["td"] - LUNEDI).dt.days.to_numpy(); w = np.floor_divide(giorni, 7); dow = x["td"].dt.dayofweek.to_numpy()
    n = PER_SETTIMANA[durata]; per_giorno = n // 5
    dentro = x["k"].to_numpy() - 1 if durata == "1h" else x["k"].to_numpy()
    return w * n + dow * per_giorno + dentro


@lru_cache(None)
def _riunioni():
    r = pd.read_csv(QUI.parent / "banche_centrali.csv"); out = {}
    for b, g in r.groupby("banca"):
        valuta, fuso = FUSI[b]
        t = pd.DatetimeIndex(pd.to_datetime(g["data"] + " " + g["ora_locale"])).tz_localize(fuso).tz_convert("UTC").tz_localize(None)
        out[valuta] = np.sort(ns(t))
    return out


def _vicino(t: np.ndarray, eventi: np.ndarray) -> np.ndarray:
    if not len(eventi): return np.zeros(len(t), bool)
    i = np.clip(np.searchsorted(eventi, t), 1, len(eventi) - 1) if len(eventi) > 1 else np.zeros(len(t), int)
    return np.minimum(np.abs(t - eventi[i]), np.abs(t - eventi[np.maximum(i - 1, 0)])) <= 5 * 60 * 10 ** 9


def notizie(coppia: str, istanti) -> np.ndarray:
    """istanti in ora di Greenwich. Vero entro 5 minuti da un dato forte o da una riunione di una delle due valute."""
    u = pd.DatetimeIndex(istanti); a = u.tz_localize("UTC"); out = np.zeros(len(u), bool)
    def ora(fuso):
        t = a.tz_convert(fuso); return (t.hour * 60 + t.minute + t.second / 60).to_numpy(), t.tz_localize(None)
    m, _ = ora(NY)
    for x in (510, 600, 840): out |= np.abs(m - x) <= 5
    m, loc = ora("Europe/London"); dopo = loc.year >= 2020
    out |= np.abs(m - 720) <= 5
    out |= np.where(dopo, np.abs(m - 420) <= 5, np.abs(m - 570) <= 5)
    m, loc = ora("Europe/Berlin"); vecchio = loc < pd.Timestamp("2022-07-01")
    out |= np.where(vecchio, np.abs(m - 825) <= 5, np.abs(m - 855) <= 5)
    for v in (coppia[:3], coppia[3:]):
        if v in _riunioni(): out |= _vicino(ns(u), _riunioni()[v])
    return out


def costi(coppia: str, istanti) -> dict:
    """Spese a un elenco di istanti di esecuzione e interessi fino all'istante seguente."""
    u = pd.DatetimeIndex(istanti); forti = notizie(coppia, u)
    compera = spese.differenza(coppia, u, forti); sc = spese.scarto(coppia) * np.where(forti, 3.0, 1.0)
    giorni = pd.date_range("2016-01-01", "2024-12-31")
    td = (u.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    i = np.clip((td - giorni[0]).days.to_numpy(), 0, len(giorni)); j = np.r_[i[1:], i[-1:]]
    out = {"compera": compera, "sc": sc, "forti": forti}
    notti = np.where(giorni.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1) * (giorni.dayofweek < 5)
    for nome, per_giorno in (("intL", spese.notte(coppia, giorni, 1)), ("intS", spese.notte(coppia, giorni, -1)), ("notti", notti)):
        cum = np.r_[0.0, np.cumsum(per_giorno)]; out[nome] = cum[j] - cum[i]
    return out


def passi(coppia: str, d, ny, x: pd.DataFrame, durata: str) -> dict:
    """Le candele che decidono (dal 4 gennaio 2016) con il loro prezzo di esecuzione."""
    t = ns(d.index); prevista_ny = x["fine"] + pd.to_timedelta(np.where(x["fine"].dt.hour == 17, 1, 0), unit="h")
    prevista = ns(pd.DatetimeIndex(prevista_ny).tz_localize(NY).tz_convert("UTC").tz_localize(None))
    fine = ns(pd.DatetimeIndex(x["fine"]).tz_localize(NY).tz_convert("UTC").tz_localize(None))
    j = np.searchsorted(t, fine, side="left"); ce = j < len(t); jj = np.minimum(j, len(t) - 1)
    te = t[jj]; ny_e = ny[jj]; td_e = (ny_e + pd.Timedelta(hours=7)).normalize()
    sett = lambda s: ((s - LUNEDI).days // 7)
    venerdi = (x["td"].dt.dayofweek == 4).to_numpy() & (sett(td_e).to_numpy() > sett(pd.DatetimeIndex(x["td"])).to_numpy())
    usa = ce & ~venerdi & (x["td"] >= LUNEDI).to_numpy()
    te, jj, prevista = te[usa], jj[usa], prevista[usa]; td = pd.DatetimeIndex(x["td"][usa])
    assert np.all(np.diff(te) > 0), f"{coppia} {durata}: esecuzioni non in fila"
    P = d["o"].to_numpy(float)[jj]; c = costi(coppia, pd.DatetimeIndex(te))
    cal = dati.calendario(); giorno = cal.searchsorted(td); assert giorno.max() < len(cal)
    bandiera = ((te - prevista) > 30 * 60 * 10 ** 9).astype(np.int8); bandiera[-1] = 2
    mossa = np.r_[P[1:] / P[:-1] - 1, 0.0]
    return {"posto": posto(x, durata)[usa].astype(np.int64), "giorno": giorno.astype(np.int64), "mossa": mossa, "prezzo": P, "te": te,
            "compera": c["compera"], "sc": c["sc"], "intL": c["intL"], "intS": c["intS"], "notti": c["notti"], "bandiera": bandiera}


def griglia(x: pd.DataFrame, M: np.ndarray, durata: str) -> np.ndarray:
    """Segnali sui posti 2016-2024: in un posto senza candela valida resta l'ultimo."""
    p = posto(x, durata); assert np.all(np.diff(p) > 0), "posti non in fila"
    i = np.searchsorted(p, np.arange(SETTIMANE * PER_SETTIMANA[durata]), side="right") - 1
    return np.where(i >= 0, M[:, np.clip(i, 0, None)], 0).astype(np.int8)


def prepara(coppia: str) -> str:
    fatti = [TMP / f"{coppia}_{p}.npz" for p in DURATE]
    if all(f.exists() for f in fatti): return coppia
    d, ny = minuti_ny(coppia)
    for p, (x, M) in segnali_candele(d, ny).items():
        a = passi(coppia, d, ny, x, p)
        tmp = TMP / f"{coppia}_{p}.tmp.npz"; np.savez(tmp, S=griglia(x, M, p), **a); tmp.rename(TMP / f"{coppia}_{p}.npz")
    return coppia


def carica(coppia: str, durata: str) -> dict:
    with np.load(TMP / f"{coppia}_{durata}.npz") as z:
        return {k: z[k] for k in z.files}


if __name__ == "__main__":
    TMP.mkdir(parents=True, exist_ok=True)
    nomi = sys.argv[1:] or ORDINE
    with Pool(2, maxtasksperchild=1) as pool:
        for i, c in enumerate(pool.imap_unordered(prepara, nomi), 1):
            print(i, c, pd.Timestamp.utcnow().strftime("%H:%M:%S"), flush=True) if i % 8 == 0 or i == len(nomi) else None
