"""Prova 076: cose in comune (dati dei depositi, segnale, istanti). Nessun rendimento qui."""
from pathlib import Path
import pandas as pd

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_076")
DATI = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p076")
FILE = DATI / "snbgwdchfsgw.csv"


def depositi() -> pd.Series:
    """Totale dei depositi a vista (TG), in miliardi, sui venerdì."""
    d = pd.read_csv(FILE, sep=";", skiprows=3, encoding="utf-8-sig", parse_dates=["Date"])
    s = d[d["D0"] == "TG"].set_index("Date")["Value"].astype(float) / 1000
    return s[(s.index.dayofweek == 4) & (s.index <= "2024-12-31")]


def segnali(soglia: float, fino: str = "2024-12-31") -> pd.Series:
    """D(v) dei venerdì con segnale la cui entrata cade nel 2016-2024."""
    s = depositi()
    d = (s - s.reindex(s.index - pd.Timedelta(days=7)).to_numpy()).round(6)
    e = d.index + pd.Timedelta(days=4)
    return d[(d >= soglia) & (e >= "2016-01-01") & (e <= "2024-12-31") & (d.index <= fino)]


def istante(martedi) -> pd.Timestamp:
    """Le 13:00 di Londra di quel giorno, in ora di Greenwich senza fuso."""
    t = pd.Timestamp(martedi).normalize() + pd.Timedelta(hours=13)
    return t.tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
