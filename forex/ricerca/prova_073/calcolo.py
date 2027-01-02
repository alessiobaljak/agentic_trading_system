"""Prova 073: dati di una coppia e chiamata del motore (forex/ricerca/prova_073/motore.cpp)."""
from __future__ import annotations
import ctypes as ct
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

QUI = Path(__file__).parent
PASSAGGIO = QUI.parent / "dati" / "p073"
U = 0.048 / 40                       # frazione del conto (coppia da sola) per 0,025 unita'
NY = "America/New_York"

REC = np.dtype([("t0", "<i8"), ("t1", "<i8"), ("soglia", "<i4"), ("lato", "<i4"), ("s", "<i4"), ("stato", "<i4"), ("lordo", "<f8"),
                ("comm", "<f8"), ("mercato", "<f8"), ("tasso", "<f8"), ("margine", "<f8"), ("lira", "<f8")])

_lib = ct.CDLL(str(PASSAGGIO / "motore.so"))
P = ct.c_void_p
_lib.simula.restype = ct.c_int64
_lib.simula.argtypes = [ct.c_int64] + [P] * 9 + [ct.c_int32] + [P] * 4 + [ct.c_int64, ct.c_int, ct.c_double] + [P] * 6
_lib.registro.argtypes = [P]


def simula(o, h, l, c, diff, m, sk, blocc, g, ng, q, rt, rm, rl, inizio, versione, comm, minuti=False):
    n = len(o); g = np.ascontiguousarray(g, np.int32)
    a = [np.ascontiguousarray(x, np.float64) for x in (o, h, l, c, diff, m, sk)] + [np.ascontiguousarray(blocc, np.uint8), g]
    q = np.ascontiguousarray(q, np.float64); r = [np.ascontiguousarray(x, np.float64) for x in (rt, rm, rl)]
    conto, netto, lordo = (np.zeros(ng) for _ in range(3)); conti = np.zeros(6, np.int64)
    emin = np.zeros(n, np.float32) if minuti else None; umin = np.zeros(n, np.int32) if minuti else None
    p = lambda x: None if x is None else x.ctypes.data
    nr = _lib.simula(n, *[p(x) for x in a], ng, p(q), *[p(x) for x in r], int(inizio), versione, comm,
                     p(conto), p(netto), p(lordo), p(emin), p(umin), p(conti))
    rec = np.empty(nr, REC); _lib.registro(rec.ctypes.data)
    return dict(conto=conto, netto=netto, lordo=lordo, rec=rec, conti=conti, emin=emin, umin=umin)


@lru_cache(None)
def istanti_forti(primo: int, ultimo: int) -> np.ndarray:
    """Ore fisse di forex/README.md nei giorni feriali e riunioni delle banche centrali, in ora di Greenwich, ordinate (microsecondi)."""
    giorni = pd.bdate_range(f"{primo}-01-01", f"{ultimo}-12-31"); tutti = []

    def aggiungi(g, ora, fuso):
        t = (g + pd.to_timedelta(ora + ":00")).tz_localize(fuso).tz_convert("UTC").tz_localize(None)
        tutti.append(t.values.astype("datetime64[us]").astype(np.int64))

    for ora in ("08:30", "10:00", "14:00"): aggiungi(giorni, ora, NY)
    aggiungi(giorni[giorni.year >= 2020], "07:00", "Europe/London")
    aggiungi(giorni[giorni.year < 2020], "09:30", "Europe/London")
    aggiungi(giorni, "12:00", "Europe/London")
    aggiungi(giorni[giorni <= pd.Timestamp("2022-06-30")], "13:45", "Europe/Berlin")
    aggiungi(giorni[giorni > pd.Timestamp("2022-06-30")], "14:15", "Europe/Berlin")
    fusi = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo",
            "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    b = b[b["data"].astype(str).str[:4].astype(int).between(primo, ultimo)]
    for banca, x in b.groupby("banca"):
        t = pd.DatetimeIndex(pd.to_datetime(x["data"].astype(str) + " " + x["ora_locale"].astype(str))).tz_localize(fusi[banca]).tz_convert("UTC").tz_localize(None)
        tutti.append(t.values.astype("datetime64[us]").astype(np.int64))
    return np.sort(np.concatenate(tutti))


def vicini(t_us: np.ndarray, eventi: np.ndarray, minuti: int = 5) -> np.ndarray:
    lim = minuti * 60_000_000
    i = np.searchsorted(eventi, t_us - lim)
    return (i < len(eventi)) & (eventi[np.minimum(i, len(eventi) - 1)] <= t_us + lim)


def cambio(valuta: str, cal: pd.DatetimeIndex, anni) -> np.ndarray:
    if valuta == "USD": return np.ones(len(cal))
    if min(anni) >= 2016: s = dati.in_dollari(valuta)
    else:                                                 # conto a parte sul 2015: chiusure del giorno di scambio dai minuti
        from forex.ricerca.coppie import TUTTE
        coppia = valuta + "USD" if valuta + "USD" in TUTTE else "USD" + valuta
        d = dati.minuti(coppia, anni)
        g = (d.index.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        s = d["c"].groupby(g).last(); s = s if coppia.startswith(valuta) else 1 / s
    return s.reindex(s.index.union(cal)).ffill().bfill().reindex(cal).to_numpy()


def prepara(coppia: str, anni=tuple(range(2015, 2025)), dal="2016-01-01", cal=None, con_tassi=True) -> dict:
    d = dati.minuti(coppia, anni)
    t = d.index.as_unit("us")
    ny = t.tz_localize("UTC").tz_convert(NY)
    td = (ny.tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    cal = dati.calendario() if cal is None else cal
    tieni = np.asarray(td <= cal[-1]); d, t, ny, td = d[tieni], t[tieni], ny[tieni], td[tieni]
    g = np.where(td < pd.Timestamp(dal), 0, cal.searchsorted(td, "left"))
    inizio = int(np.searchsorted(td.values, np.datetime64(dal)))
    forti = vicini(t.asi8, istanti_forti(min(anni), max(anni)))
    diff = spese.differenza(coppia, t, forti)
    minuto = ny.hour * 60 + ny.minute
    rt, rm, rl = (np.zeros((len(cal), 2)) for _ in range(3))
    if con_tassi:
        a, b = spese.notte(coppia, cal, 1), spese.notte(coppia, cal, -1)
        marg = (a + b) / 2
        rm[:, 0] = rm[:, 1] = marg; rt[:, 0] = a - marg; rt[:, 1] = b - marg
        if "TRY" in coppia:
            notti = np.where(cal.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
            rl[:, 0] = -0.20 / 360 * notti
    return dict(o=d["o"].to_numpy(), h=d["h"].to_numpy(), l=d["l"].to_numpy(), c=d["c"].to_numpy(), diff=diff, m=diff - spese.RICARICO,
                sk=spese.scarto(coppia) * np.where(forti, 3.0, 1.0), blocc=np.asarray((minuto >= 16 * 60 + 55) & (minuto < 18 * 60)),
                g=g, cal=cal, q=cambio(coppia[3:], cal, anni), rt=rt, rm=rm, rl=rl, inizio=inizio, t=t)


def gira(x: dict, versione: int, doppia: bool = False, minuti: bool = False) -> dict:
    m = x["m"] * 2 if doppia else x["m"]
    diff = m + spese.RICARICO if doppia else x["diff"]
    return simula(x["o"], x["h"], x["l"], x["c"], diff, m, x["sk"], x["blocc"], x["g"], len(x["cal"]), x["q"], x["rt"], x["rm"], x["rl"],
                  x["inizio"], versione, spese.RICARICO / 2, minuti)
