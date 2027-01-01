"""Le spese del forex, coppia per coppia (forex/README.md). Tutto in frazione del valore della posizione.

  differenza(coppia, istanti)            tutta la differenza fra acquisto e vendita a quell'ora, ricarico compreso (andata e ritorno ne pagano una intera)
  scarto(coppia)                         slittamento per OGNI ordine a mercato o a stop (stima)
  notte(coppia, giorni, lato)            interessi della notte di quei giorni di scambio: positivo = incassato, negativo = pagato
I prezzi di HistData sono quelli di VENDITA: chi compra paga prezzo·(1+differenza), chi vende riceve prezzo. Lo scarto si aggiunge."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca.coppie import G10

QUI = Path(__file__).parent
NY = "America/New_York"
RICARICO = 0.0001                                # la tabella è il prezzo all'ingrosso: un conto normale paga circa un punto base in più per giro
SCARTO = (0.00002, 0.0001)                       # 0,002% fra valute principali, 0,01% se c'è una emergente (stima prudente)
MARGINE = {"CZK": .02, "HUF": .02, "ZAR": .02, "MXN": .02, "PLN": .02, "TRY": .04}      # l'anno, per verso (OANDA; messico e zloty per prudenza)
MARGINE_BASE = .0075
GIOVEDI = {"USDCAD", "USDTRY"}                   # valuta a un giorno: la notte tripla è giovedì, non mercoledì


@lru_cache(None)
def _tabella() -> dict:
    d = pd.read_csv(QUI / "differenze.csv"); out = {}
    for c, g in d.groupby("coppia"):
        p = g.pivot_table(index=["giorno", "ora"], columns="anno", values="media")
        tipica = p.median(axis=1); p = p.reindex(columns=range(2016, 2025))
        p = p.apply(lambda s: np.fmax(s, tipica))                     # mai sotto la mediana degli anni: un mese solo può essere fortunato
        out[c] = p.reindex(pd.MultiIndex.from_product([range(7), range(24)])).fillna(float(np.nanmax(tipica))).to_numpy().reshape(7, 24, 9)
    return out


def differenza(coppia: str, istanti) -> np.ndarray:
    t = pd.DatetimeIndex(istanti); t = (t.tz_localize("UTC") if t.tz is None else t).tz_convert(NY)
    return _tabella()[coppia][t.dayofweek, t.hour, np.clip(t.year, 2016, 2024) - 2016] + RICARICO


def scarto(coppia: str) -> float:
    return SCARTO[0] if {coppia[:3], coppia[3:]} <= G10 else SCARTO[1]


@lru_cache(None)
def tassi() -> pd.DataFrame:
    """Tasso ufficiale di ogni valuta, in frazione l'anno, NOTO il giorno prima (spostato di un giorno)."""
    d = pd.read_csv(QUI / "tassi.csv", index_col=0, parse_dates=True)
    d = d.reindex(pd.date_range(d.index[0], d.index[-1] + pd.Timedelta(days=1))).ffill()
    return d.shift(1).bfill() / 100


def notte(coppia: str, giorni, lato: int) -> np.ndarray:
    """giorni = date di scambio (chiusura alle 17:00 di New York); lato +1 comprata, -1 venduta. Da sommare una per ogni notte tenuta."""
    g = pd.DatetimeIndex(giorni).normalize(); g = g.tz_localize(None) if g.tz is not None else g
    t = tassi().reindex(g, method="ffill"); m = max(MARGINE.get(coppia[:3], MARGINE_BASE), MARGINE.get(coppia[3:], MARGINE_BASE))
    notti = np.where(g.dayofweek == (3 if coppia in GIOVEDI else 2), 3, 1) * (g.dayofweek < 5)
    return (lato * (t[coppia[:3]] - t[coppia[3:]]).to_numpy() - m) / 360 * notti
