"""Mattoni della prova 87. Le ricette usano solo `lavorativi`, `noto_dal`, `noti` (quando un dato è noto) e `bce` (cambi ufficiali, per l'addestramento);
il resto (`fondi`, `dollari_e_patrimonio`, `rendimenti_valute`) serve solo ai tentativi."""
from __future__ import annotations
from functools import lru_cache
import numpy as np
import pandas as pd
from pandas.tseries.holiday import AbstractHolidayCalendar, GoodFriday, EasterMonday, USFederalHolidayCalendar, Holiday, MO
from pandas.tseries.offsets import DateOffset
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_087 import flussi, prezzi

CONTRO = {"EUR": ("EURUSD", 1), "GBP": ("GBPUSD", 1), "AUD": ("AUDUSD", 1), "NZD": ("NZDUSD", 1), "JPY": ("USDJPY", -1), "CHF": ("USDCHF", -1), "CAD": ("USDCAD", -1), "SEK": ("USDSEK", -1),
          "NOK": ("USDNOK", -1), "DKK": ("USDDKK", -1), "PLN": ("USDPLN", -1), "HUF": ("USDHUF", -1), "CZK": ("USDCZK", -1), "MXN": ("USDMXN", -1), "ZAR": ("USDZAR", -1), "TRY": ("USDTRY", -1),
          "SGD": ("USDSGD", -1), "HKD": ("USDHKD", -1)}
G9 = "EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()


class _Londra(AbstractHolidayCalendar):
    rules = [GoodFriday, EasterMonday, Holiday("maggio", month=5, day=1, offset=DateOffset(weekday=MO(1))), Holiday("maggio2", month=5, day=31, offset=DateOffset(weekday=MO(-1))),
             Holiday("agosto", month=8, day=31, offset=DateOffset(weekday=MO(-1))), Holiday("s", month=12, day=26)]


@lru_cache(None)
def lavorativi() -> pd.DatetimeIndex:
    """Lunedì-venerdì senza le feste americane e inglesi: più feste si tolgono, più tardi un dato è noto (prudente)."""
    a, b = "1996-01-01", str((ar.FINE + pd.Timedelta(days=15)).date())
    via = USFederalHolidayCalendar().holidays(a, b).union(_Londra().holidays(a, b)).union(pd.to_datetime([f"{y}-{x}" for y in range(1996, ar.FINE.year + 2) for x in ("12-25", "01-01")]))
    via = via.union(pd.to_datetime(["2020-05-08", "2022-06-02", "2022-06-03", "2022-09-19", "2023-05-08"])); g = pd.bdate_range(a, b); return g[~g.isin(via)]


def noto_dal(giorni, ritardo: int = 2) -> pd.DatetimeIndex:
    """Il giorno in cui, alle 8:05 di Londra, il dato del giorno d si può usare: il secondo giorno lavorativo dopo d."""
    g = lavorativi(); i = g.searchsorted(pd.DatetimeIndex(giorni), side="right") - 1 + ritardo; return g[np.minimum(i, len(g) - 1)]


def noti(tab, giorni, ritardo: int = 2):
    """La tabella (indice = giorno del dato) come la si conosce alle 8:05 di Londra di ognuno dei `giorni`: l'ultima riga già nota."""
    k = noto_dal(tab.index, ritardo); pos = k.searchsorted(pd.DatetimeIndex(giorni), side="right") - 1
    out = tab.reindex(tab.index[np.maximum(pos, 0)]); out.index = pd.DatetimeIndex(giorni); return out[pos >= 0] if (pos >= 0).all() else out.where(pd.Series(pos >= 0, index=out.index), axis=0) if isinstance(out, pd.Series) else out.mul(np.where(pos >= 0, 1.0, np.nan), axis=0)


@lru_cache(None)
def fondi() -> tuple:
    """(valore, quote) di tutti i fondi, un giorno per riga (giorni di borsa americani), le quote mancanti ripetono le ultime."""
    nav, q = {}, {}
    for n in flussi.TUTTI:
        d = flussi.fondo(n); nav[n], q[n] = d.nav, d.quote
    nav, q = pd.DataFrame(nav).sort_index(), pd.DataFrame(q).sort_index(); g = q.index[q["EWJ"].notna() | q["EWA"].notna()]
    vivo = lambda t: t.ffill().where(t.bfill().notna()).reindex(g)
    return vivo(nav), vivo(q)


@lru_cache(None)
def dollari_e_patrimonio() -> tuple:
    """Flusso del giorno in dollari (o nella valuta del fondo) e patrimonio della sera prima allo stesso valore di quota: il cambio di oggi non entra nel flusso."""
    nav, q = fondi(); return q.diff() * nav, q.shift(1) * nav


@lru_cache(None)
def rendimenti_valute() -> pd.DataFrame:
    """Valuta contro dollaro, dalle 8:05 di Londra di T alle 8:05 del giorno dopo, senza interessi; giorni di Londra con EURUSD."""
    p = {v: prezzi.ore(c)[8] ** s for v, (c, s) in CONTRO.items()}; return pd.DataFrame(p).sort_index()


@lru_cache(None)
def bce() -> pd.DataFrame:
    """Dollari per unità di valuta al cambio delle 14:15 di Francoforte, dal 1999 (solo storia)."""
    d = ar.cambi_bce(); e = d["USD"]; return pd.DataFrame({v: (e if v == "EUR" else e / pd.to_numeric(d[v], errors="coerce")) for v in CONTRO if v == "EUR" or v in d.columns})
