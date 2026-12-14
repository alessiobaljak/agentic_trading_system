"""Prova 50: scarica gli indici Cboe (cdn.cboe.com, si segue il rinvio 307), il rapporto put/call delle azioni e PUTW (Yahoo).
Tutto tagliato al 31/12/2024 (vault.taglia) PRIMA di salvare, in dati/p50_*. Lancio: python3 -m stock.ricerca.prova_050.scarica"""
from __future__ import annotations
import io
import pandas as pd
import requests
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

INDICI = ["SKEW", "VIX9D", "VVIX", "PUT", "BXM", "WPUT", "PPUT", "CLL", "CNDR", "BFLY", "COR3M"]
URL = "https://cdn.cboe.com/api/global/us_indices/daily_prices/{}_History.csv"
URL_PC = "https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/equitypc.csv"


def file(n: str):
    return DATI / f"p50_cboe_{n}.csv"


def _scarica_cboe(n: str) -> pd.DataFrame:
    r = requests.get(URL.format(n), timeout=60, allow_redirects=True)
    r.raise_for_status()
    d = pd.read_csv(io.StringIO(r.text))
    d["DATE"] = pd.to_datetime(d["DATE"], format="%m/%d/%Y")
    d = d.set_index("DATE").sort_index()
    d.index.name = "Date"
    d = d.rename(columns={n: "Close", "CLOSE": "Close"})
    return vault.taglia(d)


def indice(n: str) -> pd.DataFrame:
    f = file(n)
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    d = _scarica_cboe(n)
    vault.controlla_serie(d)
    d.to_csv(f)
    return d


def putcall() -> pd.DataFrame:
    f = DATI / "p50_cboe_equitypc.csv"
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    r = requests.get(URL_PC, timeout=60)
    r.raise_for_status()
    righe = r.text.splitlines()
    i = next(k for k, l in enumerate(righe) if l.startswith("DATE"))
    d = pd.read_csv(io.StringIO("\n".join(righe[i:])))
    d.columns = [c.strip() for c in d.columns]
    d["DATE"] = pd.to_datetime(d["DATE"].str.strip(), format="%m/%d/%Y")
    d = d.set_index("DATE").sort_index()
    d.index.name = "Date"
    d = vault.taglia(d)
    vault.controlla_serie(d)
    d.to_csv(f)
    return d


def putw() -> pd.DataFrame:
    """PUTW: Yahoo non la conosce piu' (404, 14/12/2026): si usa Alpaca (barre giornaliere, aggiustate per dividendi e frazionamenti)."""
    f = DATI / "p50_alpaca_PUTW.csv"
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    from stock.ricerca.dati_comuni import barre_alpaca
    d = barre_alpaca("PUTW", "1Day", "2016-01-01", "2024-12-31", "all")
    d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    d.index.name = "Date"
    d = vault.taglia(d)
    vault.controlla_serie(d)
    d.to_csv(f)
    return d


if __name__ == "__main__":
    for n in INDICI:
        d = indice(n)
        print(n, len(d), d.index[0].date(), d.index[-1].date(), "colonne", list(d.columns), "nan", int(d["Close"].isna().sum()))
    p = putcall()
    print("putcall", len(p), p.index[0].date(), p.index[-1].date())
    try:
        w = putw()
        print("PUTW", len(w), w.index[0].date(), w.index[-1].date())
    except Exception as e:
        print("PUTW non scaricato:", type(e).__name__, str(e)[:100])
