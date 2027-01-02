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
from forex.ricerca.coppie import G10, INCROCI, PRINCIPALI
from forex.ricerca.scarica import CAMPIONI, CAMPIONI_CHIUSI, MESE_PER_MESE

QUI = Path(__file__).parent
NY = "America/New_York"
RICARICO = 0.00007                               # commissione vera per giro: Dukascopy Bank (Ginevra), 35 dollari per milione a ogni ordine, letta il 2 gennaio 2027. Fino alla prova 41 era 0,0001 (stima da Swissquote)
SCARTO = (0.00002, 0.0001)                       # 0,002% fra valute principali, 0,01% se c'è una emergente (stima prudente)
MARGINE = {"CZK": .02, "HUF": .02, "ZAR": .02, "MXN": .02, "PLN": .02, "TRY": .04}      # l'anno, per verso (OANDA; messico e zloty per prudenza)
MARGINE_BASE = .0075
GIOVEDI = {"USDCAD", "USDTRY"}                   # valuta a un giorno: la notte tripla è giovedì, non mercoledì


CHIUSO = QUI / "dati" / "chiuso"                    # le tabelle del 2025-2026, scritte solo da un'apertura (scarica.py chiuso NNN)
CHIUSURA = (0.0001, 0.00054)                     # fra le 16:55 e le 17:00 di New York la differenza si allarga più della media dell'ora (revisione del 1° gennaio 2027)


def _leggi(nome: str, **k) -> pd.DataFrame:
    return pd.concat([pd.read_csv(f, **k) for f in (QUI / nome, CHIUSO / nome) if f.exists()])


@lru_cache(None)
def _tabella() -> dict:
    """Per ogni coppia: differenza[mese da gennaio 2016][giorno della settimana][ora di New York]; vuota (NaN) nei mesi senza campione."""
    d = _leggi("differenze.csv"); out = {}; mappa = {**CAMPIONI, **CAMPIONI_CHIUSI}; n = 12 * (int(d["anno"].max()) - 2015)
    intera = pd.MultiIndex.from_product([range(7), range(24)])
    for c, g in d.groupby("coppia"):
        p = g.pivot_table(index=["giorno", "ora"], columns=["anno", "mese"], values="media").reindex(intera); t = np.full((n, 7, 24), np.nan)
        if c in MESE_PER_MESE:                                            # la lira: ogni mese il suo valore; un'ora vuota prende la media di quell'ora, poi il massimo del mese
            for a, m in p.columns:
                x = p[(a, m)].unstack(); x = x.fillna(x.mean()).fillna(float(np.nanmax(x.to_numpy()))); t[(a - 2016) * 12 + m - 1] = x.to_numpy()
        else:
            tipica = p[[k for k in p.columns if k[0] <= 2024]].median(axis=1)
            for (a, m), mesi in mappa.items():
                if (a, m) not in p.columns: continue
                x = np.fmax(p[(a, m)], tipica).fillna(float(np.nanmax(tipica))).to_numpy().reshape(7, 24)      # mai sotto la mediana degli anni: un mese solo può essere fortunato
                for k in mesi: t[(a - 2016) * 12 + k - 1] = x
        out[c] = t
    return out


def differenza(coppia: str, istanti, forti=None) -> np.ndarray:
    """forti: vero dove cade una notizia forte; lì si allarga per 3 la differenza del mercato, mai la commissione (2 gennaio 2027)."""
    t = pd.DatetimeIndex(istanti); t = (t.tz_localize("UTC") if t.tz is None else t).tz_convert(NY); tab = _tabella()[coppia]
    k = np.maximum((t.year - 2016) * 12 + t.month - 1, 0)                                                # prima del 2016 vale gennaio 2016
    if len(k) and k.max() >= len(tab): raise ValueError(f"nessuna differenza misurata dopo {2015 + len(tab) // 12}: serve l'apertura (scarica.py chiuso NNN)")
    v = tab[k, t.dayofweek, t.hour] + np.where((t.hour == 16) & (t.minute >= 55), CHIUSURA[0 if coppia in PRINCIPALI + INCROCI else 1], 0.0)
    v = v * np.where(np.asarray(forti, bool), 3.0, 1.0) + RICARICO if forti is not None else v + RICARICO
    if np.isnan(v).any(): raise ValueError(f"{coppia}: mese senza campione della differenza, per esempio {t[np.isnan(v)][0]}")
    return v


def scarto(coppia: str) -> float:
    return SCARTO[0] if {coppia[:3], coppia[3:]} <= G10 else SCARTO[1]


@lru_cache(None)
def tassi() -> pd.DataFrame:
    """Tasso ufficiale di ogni valuta, in frazione l'anno, NOTO il giorno prima (spostato di un giorno)."""
    d = _leggi("tassi.csv", index_col=0, parse_dates=True); d = d[~d.index.duplicated()].sort_index()
    d = d.reindex(pd.date_range(d.index[0], d.index[-1] + pd.Timedelta(days=1))).ffill()
    return d.shift(1).bfill() / 100


def notte(coppia: str, giorni, lato: int) -> np.ndarray:
    """giorni = date di scambio (chiusura alle 17:00 di New York); lato +1 comprata, -1 venduta. Da sommare una per ogni notte tenuta."""
    g = pd.DatetimeIndex(giorni).normalize(); g = g.tz_localize(None) if g.tz is not None else g
    if len(g) and g.max() > tassi().index[-1]: raise ValueError(f"tassi noti solo fino al {tassi().index[-1].date()}: serve l'apertura (scarica.py chiuso NNN)")
    t = tassi().reindex(g, method="ffill"); m = max(MARGINE.get(coppia[:3], MARGINE_BASE), MARGINE.get(coppia[3:], MARGINE_BASE))
    notti = np.where(g.dayofweek == (3 if coppia in GIOVEDI else 2), 3, 1) * (g.dayofweek < 5)
    return (lato * (t[coppia[:3]] - t[coppia[3:]]).to_numpy() - m) / 360 * notti
