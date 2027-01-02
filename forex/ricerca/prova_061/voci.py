"""Prova 61: le voci del calendario, i segni e il giorno di ogni uscita."""
from __future__ import annotations
import re
import numpy as np
import pandas as pd

FILE = "/home/user/agentic_trading_system/forex/ricerca/dati/p061/tmp/scarico/cal_fino2024.csv.gz"
VALUTE = "USD EUR GBP JPY AUD NZD CAD CHF".split()
VOCI = {
    "USD": "Non-Farm Employment Change;ADP Non-Farm Employment Change;Unemployment Rate;Unemployment Claims;ISM Manufacturing PMI;ISM Services PMI;Flash Manufacturing PMI;Flash Services PMI;Retail Sales m/m;Core Retail Sales m/m;Industrial Production m/m;Durable Goods Orders m/m;CB Consumer Confidence;Prelim UoM Consumer Sentiment;Advance GDP q/q;Prelim GDP q/q;JOLTS Job Openings;Philly Fed Manufacturing Index;Empire State Manufacturing Index",
    "EUR": "German Flash Manufacturing PMI;German Flash Services PMI;French Flash Manufacturing PMI;French Flash Services PMI;Flash Manufacturing PMI;Flash Services PMI;German ifo Business Climate;German ZEW Economic Sentiment;German Factory Orders m/m;German Industrial Production m/m;German Retail Sales m/m;Retail Sales m/m;Industrial Production m/m;German Unemployment Change;Unemployment Rate;Prelim Flash GDP q/q;German Prelim GDP q/q;Sentix Investor Confidence",
    "GBP": "Flash Manufacturing PMI;Flash Services PMI;Final Manufacturing PMI;Final Services PMI;Construction PMI;Claimant Count Change;Unemployment Rate;Average Earnings Index 3m/y;Retail Sales m/m;GDP m/m;Prelim GDP q/q;Manufacturing Production m/m;Industrial Production m/m;GfK Consumer Confidence;CBI Realized Sales",
    "JPY": "Tankan Manufacturing Index;Tankan Non-Manufacturing Index;Flash Manufacturing PMI;Prelim Industrial Production m/m;Retail Sales y/y;Household Spending y/y;Core Machinery Orders m/m;Unemployment Rate;Prelim GDP q/q;Economy Watchers Sentiment;Average Cash Earnings y/y",
    "AUD": "Employment Change;Unemployment Rate;Retail Sales m/m;GDP q/q;Building Approvals m/m;Private Capital Expenditure q/q;Wage Price Index q/q;Construction Work Done q/q",
    "NZD": "Employment Change q/q;Unemployment Rate;GDP q/q;Retail Sales q/q;Core Retail Sales q/q;Labor Cost Index q/q",
    "CAD": "Employment Change;Unemployment Rate;GDP m/m;Retail Sales m/m;Core Retail Sales m/m;Manufacturing Sales m/m;Wholesale Sales m/m;Ivey PMI;Building Permits m/m;Housing Starts",
    "CHF": "KOF Economic Barometer;Manufacturing PMI;Retail Sales y/y;GDP q/q;SECO Consumer Climate;Unemployment Rate",
}
VOCI = {v: t.split(";") for v, t in VOCI.items()}
ROVESCIATE = {"Unemployment Rate", "Unemployment Claims", "German Unemployment Change", "Claimant Count Change"}
MOLTIPLICA = {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}


def pulito(s: str) -> float:
    """La regola: si toglie % K M B T , < > e si legge il numero; NaN se non si può."""
    try: return float(re.sub(r"[%KMBT,<>\s]", "", s))
    except ValueError: return float("nan")


def suffisso(s: str) -> str:
    return "".join(c for c in s if c in "KMBT")


def leggi() -> pd.DataFrame:
    d = pd.read_csv(FILE, dtype=str, keep_default_na=False)
    d = d[pd.to_datetime(d["utc"], utc=True) <= pd.Timestamp("2024-12-31 23:59:59", tz="UTC")].copy()
    t = pd.to_datetime(d["utc"], utc=True)
    d["giorno"] = (t.dt.tz_convert("Asia/Tehran") + pd.Timedelta(hours=1)).dt.tz_localize(None).dt.normalize()
    return d[d["giorno"] <= pd.Timestamp("2024-12-31")]


def uscite(unita: bool = False) -> pd.DataFrame:
    """Una riga per uscita contata: valuta, voce, giorno, segno. unita=True: K M B T come moltiplicatori."""
    d = leggi()
    d = d[[e in VOCI.get(c, ()) for c, e in zip(d["Currency"], d["Event"])]].copy()
    a = d["Actual"].map(pulito); f = d["Forecast"].map(pulito)
    if unita:
        a = a * d["Actual"].map(lambda s: MOLTIPLICA.get(suffisso(s), 1.0)); f = f * d["Forecast"].map(lambda s: MOLTIPLICA.get(suffisso(s), 1.0))
    d["segno"] = np.sign(a - f) * np.where(d["Event"].isin(ROVESCIATE), -1, 1)
    return d[d["segno"].notna()].rename(columns={"Currency": "valuta", "Event": "voce"})
