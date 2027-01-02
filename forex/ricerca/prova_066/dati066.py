"""Prova 066: un anno di minuti di tutte le coppie sulla stessa griglia, con spese, cambi in dollari, calendario e interessi."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

QUI = Path(__file__).resolve().parent
TMP = QUI.parent / "dati" / "p066" / "tmp"
G23 = ("AUDJPY AUDNZD AUDUSD CADJPY CHFJPY EURAUD EURCAD EURCHF EURGBP EURJPY EURNZD EURUSD GBPAUD GBPCAD GBPCHF GBPJPY GBPUSD "
       "NZDCAD NZDJPY NZDUSD USDCAD USDCHF USDJPY").split()
VALUTE = sorted({c[:3] for c in TUTTE} | {c[3:] for c in TUTTE})
BANCHE = {"BCE": ("EUR", "Europe/Berlin"), "FED": ("USD", "America/New_York"), "BOE": ("GBP", "Europe/London"), "BOJ": ("JPY", "Asia/Tokyo"),
          "RBA": ("AUD", "Australia/Sydney"), "SNB": ("CHF", "Europe/Zurich"), "RIKSBANK": ("SEK", "Europe/Stockholm"), "NORGES": ("NOK", "Europe/Oslo")}


def riunioni() -> dict:
    """Per valuta: i minuti (Greenwich) degli annunci."""
    d = pd.read_csv(QUI.parent / "banche_centrali.csv")
    out = {}
    for r in d.itertuples():
        valuta, fuso = BANCHE[r.banca]
        t = pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(fuso).tz_convert("UTC").tz_localize(None)
        out.setdefault(valuta, []).extend(t + pd.Timedelta(minutes=k) for k in range(5))
    return {k: pd.DatetimeIndex(v) for k, v in out.items()}


def ore_fisse(g: pd.DatetimeIndex) -> np.ndarray:
    """Le ore del README con la spesa per 3, per 5 minuti."""
    u = g.tz_localize("UTC")
    ny, lo, fr = (u.tz_convert(z) for z in ("America/New_York", "Europe/London", "Europe/Berlin"))

    def in_(t, h, m):
        x = np.asarray(t.hour) * 60 + np.asarray(t.minute) - (h * 60 + m)
        return (x >= 0) & (x < 5)
    anno_lo = np.asarray(lo.year)
    prima_luglio22 = np.asarray(g < pd.Timestamp("2022-07-01"))
    return (in_(ny, 8, 30) | in_(ny, 10, 0) | in_(ny, 14, 0) | (in_(lo, 7, 0) & (anno_lo >= 2020)) | (in_(lo, 9, 30) & (anno_lo < 2020))
            | in_(lo, 12, 0) | (in_(fr, 13, 45) & prima_luglio22) | (in_(fr, 14, 15) & ~prima_luglio22))


def carica(coppie: list, anno: int, ultimi_cambi: dict, fine: str = "2024-12-31") -> dict:
    pezzi = {}
    for c in coppie:
        pezzi[c] = dati.minuti(c, [anno])[["o", "h", "l", "c"]]
    g = pezzi[coppie[0]].index
    for c in coppie[1:]:
        g = g.union(pezzi[c].index)
    ny = g.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    giorno = (ny + pd.Timedelta(hours=7)).normalize()
    tieni = giorno <= pd.Timestamp(fine)
    g, ny, giorno = g[tieni], ny[tieni], giorno[tieni]
    nt, npa = len(g), len(coppie)
    A = {k: np.full((nt, npa), np.nan) for k in "ohlc"}
    s = np.zeros((nt, npa))
    fisse = ore_fisse(g)
    banche = riunioni()
    for p, c in enumerate(coppie):
        d = pezzi[c]
        d = d[d.index.isin(g)]
        pos = g.get_indexer(d.index)
        for k in "ohlc":
            A[k][pos, p] = d[k].to_numpy()
        forti = fisse.copy()
        for v in (c[:3], c[3:]):
            if v in banche:
                forti |= g.isin(banche[v])
        s[pos, p] = spese.differenza(c, d.index, forti[pos])
        pezzi[c] = None
    uq = np.ones((nt, npa))
    for p, c in enumerate(coppie):
        q = c[3:]
        if q == "USD":
            continue
        cambio, dritto = (q + "USD", True) if q + "USD" in TUTTE else ("USD" + q, False)
        x = pd.Series(A["c"][:, coppie.index(cambio)]).ffill()
        x = x.fillna(ultimi_cambi[cambio]) if cambio in ultimi_cambi else x.bfill()
        uq[:, p] = x.to_numpy() if dritto else 1 / x.to_numpy()
    for p, c in enumerate(coppie):
        x = A["c"][:, p]
        x = x[~np.isnan(x)]
        ultimi_cambi[c] = float(x[-1])
    mdg = np.asarray(ny.hour) * 60 + np.asarray(ny.minute)
    comprabile = ~((mdg >= 16 * 60 + 55) & (mdg < 18 * 60))
    tm = g.values.astype("datetime64[m]").astype(np.int64)
    return dict(o=A["o"], h=A["h"], l=A["l"], c=A["c"], s=s, uq=uq, comprabile=np.asarray(comprabile), giorno=giorno, tm=tm)


def giorni_e_tassi(giorno: pd.DatetimeIndex, cal: pd.DatetimeIndex, coppie: list, interessi: bool = True):
    """fine_giorno[i] = posto nel calendario se i è l'ultimo minuto di quel giorno di scambio; parte dei tassi, margine e notti per ogni giorno."""
    nt = len(giorno)
    ultimo_del_giorno = np.r_[giorno[1:] != giorno[:-1], True]
    fine = np.where(ultimo_del_giorno, cal.get_indexer(giorno), -1)
    rL = np.zeros((len(cal), len(coppie)))
    mg = rL.copy()
    notti = rL.copy()
    if interessi:
        validi = cal >= pd.Timestamp("2016-01-01")
        gg = cal[validi]
        for p, c in enumerate(coppie):
            a, b = spese.notte(c, gg, 1), spese.notte(c, gg, -1)
            rL[validi, p], mg[validi, p] = (a - b) / 2, (a + b) / 2
            notti[validi, p] = np.where(gg.dayofweek == (3 if c in spese.GIOVEDI else 2), 3, 1)
    assert len(fine) == nt
    return np.asarray(fine, np.int64), rL, mg, notti
