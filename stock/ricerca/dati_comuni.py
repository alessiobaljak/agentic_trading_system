"""I dati comuni delle prove delle azioni (12 dicembre 2026). Tutto passa da vault.taglia(): niente dopo il 31 dicembre 2024.

    from stock.ricerca.dati_comuni import FONDI, giornalieri_yahoo, barre_alpaca
    px = giornalieri_yahoo(FONDI)                       # {simbolo: DataFrame Open High Low Close AdjClose Volume}, dal 1999
    m = barre_alpaca("SPY", "1Min", "2016-01-01", "2016-02-01")   # barre al minuto, ora di New York

I dati scaricati restano in stock/ricerca/dati/ (ignorati da git). Le chiavi di Alpaca non stanno qui né in nessuna variabile: le
aggiunge il proxy dell'ambiente alle richieste verso data.alpaca.markets.
"""
from __future__ import annotations

import time
from pathlib import Path

import pandas as pd

try:
    from . import vault
except ImportError:  # lanciato come script dalla cartella
    import vault  # type: ignore

DATI = Path(__file__).with_name("dati")
SETTORI = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]   # i 9 fondi settoriali SPDR nati il 16 dicembre 1998
INDICI = ["SPY", "QQQ", "IWM", "DIA"]
FONDI = SETTORI + INDICI
INIZIO_YAHOO = "1999-01-04"
NEW_YORK = "America/New_York"


def giornalieri_yahoo(simboli: list[str], inizio: str = INIZIO_YAHOO) -> dict[str, pd.DataFrame]:
    """Prezzi giornalieri Yahoo (auto_adjust=False), con AdjOpen = Open × AdjClose/Close. Tagliati al periodo di sviluppo."""
    import yfinance as yf

    DATI.mkdir(exist_ok=True)
    fuori: dict[str, pd.DataFrame] = {}
    for s in simboli:
        f = DATI / f"yahoo_{s}.csv"
        if f.exists():
            d = pd.read_csv(f, index_col=0, parse_dates=True)
        else:
            d = yf.download(s, start=inizio, end="2025-01-01", progress=False, auto_adjust=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            d = d.rename(columns={"Adj Close": "AdjClose"})
            d = vault.taglia(d)
            d.to_csv(f)
        d = vault.taglia(d)
        d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
        fuori[s] = d
    return fuori


def barre_alpaca(simbolo: str, intervallo: str, inizio: str, fine: str, aggiustamento: str = "all") -> pd.DataFrame:
    """Barre di Alpaca (tutte le borse) fra inizio e fine (date ISO), indice in ora di New York. Fine tagliata al 31/12/2024."""
    import requests

    fine = min(pd.Timestamp(fine), vault.FINE_SVILUPPO + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    DATI.mkdir(exist_ok=True)
    f = DATI / f"alpaca_{simbolo}_{intervallo}_{inizio}_{fine}_{aggiustamento}.csv.gz"
    if f.exists():
        return vault.taglia(_leggi(f))
    righe, pagina = [], None
    while True:
        par = {"symbols": simbolo, "timeframe": intervallo, "start": inizio, "end": fine, "limit": 10000,
               "adjustment": aggiustamento, "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
        if r.status_code == 429:
            time.sleep(3)
            continue
        r.raise_for_status()
        j = r.json()
        righe += (j.get("bars") or {}).get(simbolo, [])
        pagina = j.get("next_page_token")
        if not pagina:
            break
    if not righe:
        return pd.DataFrame()
    d = pd.DataFrame(righe).rename(columns={"t": "ora", "o": "Open", "h": "High", "l": "Low", "c": "Close", "v": "Volume",
                                            "n": "Scambi", "vw": "PrezzoMedio"})
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(NEW_YORK)
    d = d.set_index("ora").sort_index()
    d = d[d.index.tz_localize(None).normalize() <= vault.FINE_SVILUPPO]
    d.to_csv(f)
    return d


def _leggi(f: Path) -> pd.DataFrame:
    d = pd.read_csv(f, index_col=0)
    d.index = pd.to_datetime(d.index, utc=True).tz_convert(NEW_YORK)
    return d
