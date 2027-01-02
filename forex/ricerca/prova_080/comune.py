"""Prova 080: quello che serve a tutte le famiglie della ricerca (pannelli, ore, spese a ogni istante)."""
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.coppie import *
DOVE = ar.DATI / "p080"
g = pd.DatetimeIndex(np.load(DOVE / "griglia.npy")); ix = {c: i for i, c in enumerate(TUTTE)}
NY = g.tz_localize("UTC").tz_convert("America/New_York"); LO = g.tz_localize("UTC").tz_convert("Europe/London")
TK = g.tz_localize("UTC").tz_convert("Asia/Tokyo"); FR = g.tz_localize("UTC").tz_convert("Europe/Berlin")
FUSI = {"NY": NY, "LO": LO, "TK": TK, "FR": FR}
mny, mlo, mtk, mfr = [(x.hour * 60 + x.minute).to_numpy() for x in (NY, LO, TK, FR)]
giorno = (NY.tz_localize(None) + pd.Timedelta(hours=7)).normalize()          # giorno di scambio, data in cui finisce
anno = giorno.year.to_numpy(); dow = giorno.dayofweek.to_numpy()
V28 = [c for c in TUTTE if c in PRINCIPALI + INCROCI]; i28 = [ix[c] for c in V28]


def carica(n, mmap=True): return np.load(DOVE / f"{n}.npy", mmap_mode="r" if mmap else None)


def _forti():
    f = np.isin(mny, [510, 600, 840]) | (np.where(NY.year >= 2020, mlo == 420, mlo == 570)) | (mlo == 720)
    f |= np.where(g < pd.Timestamp("2022-07-01"), mfr == 825, mfr == 855); r = ar.riunioni(); fusi = {}
    for b, d, o in zip(r.banca, r.data, r.ora_locale):
        z = FUSO[b]; t = pd.Timestamp(f"{d} {o}").tz_localize(z).tz_convert("UTC").tz_localize(None).floor("5min")
        for k in (-5, 0, 5): fusi[t + pd.Timedelta(minutes=k)] = 1
    return f | g.isin(list(fusi))


def _fusi():
    return {"BCE": "Europe/Berlin"}


r = ar.riunioni(); NOMI_BANCHE = sorted(r.banca.unique())
FUSO = {}
for b in NOMI_BANCHE:
    k = b.lower()
    FUSO[b] = ("America/New_York" if k.startswith(("fed", "sta", "usa", "fomc")) else "Europe/Berlin" if k.startswith(("bce", "eur")) else "Europe/London" if k.startswith(("boe", "ing", "banca d")) else
               "Asia/Tokyo" if k.startswith(("boj", "gia")) else "Australia/Sydney" if k.startswith(("rba", "aus")) else "Europe/Zurich" if k.startswith(("snb", "bns", "svi")) else
               "Europe/Stockholm" if k.startswith(("rik", "sve")) else "Europe/Oslo" if k.startswith(("nor",)) else None)


def spese_pannello():
    """Differenza di un giro comprando in t, e scarto di un ordine in t (per 3 nelle ore forti)."""
    f = DOVE / "D.npy"
    if not f.exists():
        fo = _forti(); D = np.stack([spese.differenza(c, g, fo) for c in TUTTE], 1).astype("f4"); np.save(f, D); np.save(DOVE / "forti.npy", fo)
    D = np.load(f); fo = np.load(DOVE / "forti.npy"); s = np.array([spese.scarto(c) for c in TUTTE], "f4")
    return D, fo, s[None] * np.where(fo, 3, 1)[:, None].astype("f4")
