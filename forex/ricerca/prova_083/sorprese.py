"""Prova 83: le sorprese dei dati economici (uscito meno previsto) in unita' delle sorprese passate dello stesso dato, per area e per tipo, sommate per giorno di uscita."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar
AREE = ("USD", "EUR", "CNY", "GBP", "JPY", "AUD", "CAD", "CHF", "NZD")


def _num(s):
    m = s.astype(str).str.replace(",", "").str.strip().str.extract(r"^(-?\d+\.?\d*)\s*([KMBT%]?)")
    return pd.to_numeric(m[0], errors="coerce") * m[1].map({"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}).fillna(1)


def eventi() -> pd.DataFrame:
    """Una riga per dato con previsto e uscito: z = sorpresa divisa per la deviazione delle sorprese PRECEDENTI dello stesso dato (almeno 8), col segno girato per disoccupati e richieste di sussidio."""
    c = ar.calendario_economico(); c["a"], c["f"] = _num(c.Actual), _num(c.Forecast); c = c[c.a.notna() & c.f.notna()].sort_values("giorno", kind="stable"); s = c.a - c.f
    inv = c.Event.str.contains("Unemployment|Jobless|Claimant|Claims|Insolvenc|Delinquen", case=False); c["s"] = np.where(inv, -s, s)
    p = c.Event.str.contains("CPI|PPI|Price|Inflation|Earnings|Wage|Hourly|HPI|Deflator|RPI", case=False)
    t = c.Event.str.contains("Rate Statement|Official|Funds Rate|Refinancing|Interest|Auction|Bank Rate|Cash Rate|Overnight|Repo", case=False) & ~c.Event.str.contains("Unemployment", case=False)
    c["tipo"] = np.where(t, "tasso", np.where(p, "prez", "cresc"))
    sd = c.groupby(["Currency", "Event"]).s.transform(lambda x: x.expanding(8).std().shift(1)); c = c[sd > 0]; c["z"] = (c.s / sd[sd > 0]).clip(-3, 3)
    c["peso"] = c.Impact.map({"High Impact Expected": 1.0, "Medium Impact Expected": .5, "Low Impact Expected": .25}).fillna(0.0); return c


def per_giorno(c: pd.DataFrame, g: pd.DatetimeIndex, maschera, pesi=True) -> pd.Series:
    """Somma delle sorprese per giorno di g (un dato uscito di festa va al giorno dopo)."""
    k = c[maschera]; d = (k.z * (k.peso if pesi else 1.0)).groupby(k.giorno).sum(); i = g.searchsorted(d.index); ok = i < len(g)
    return pd.Series(d.to_numpy()[ok], g[i[ok]]).groupby(level=0).sum().reindex(g).fillna(0.0)
