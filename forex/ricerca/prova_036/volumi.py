"""Scarico (una volta sola) dei volumi dei contratti a termine, volume relativo e controllo delle date. Niente rendimenti."""
import json, time, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p036")
VALUTE = {"EUR": "6E", "GBP": "6B", "JPY": "6J", "AUD": "6A", "CAD": "6C", "CHF": "6S", "NZD": "6N"}
DA, A = 1420070400, 1735689599
FINE = pd.Timestamp("2024-12-31")


def scarica():
    QUI.mkdir(parents=True, exist_ok=True)
    for v, s in VALUTE.items():
        f = QUI / f"volumi_{v}.csv"
        if f.exists():
            continue
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{s}=F?period1={DA}&period2={A}&interval=1d"
        r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60))["chart"]["result"][0]
        g = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
        d = pd.DataFrame({"giorno": g, "volume": r["indicators"]["quote"][0]["volume"]})
        d = d[(d["giorno"] >= "2015-01-01") & (d["giorno"] <= FINE)]
        d["scaricato_utc"] = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")
        d.to_csv(f, index=False)
        time.sleep(3)


def passaggio(giorni: pd.DatetimeIndex) -> np.ndarray:
    fuori = np.zeros(len(giorni), bool)
    for a in range(2014, 2026):
        for m in (3, 6, 9, 12):
            primo = pd.Timestamp(a, m, 1)
            terzo = primo + pd.Timedelta(days=(2 - primo.dayofweek) % 7 + 14)
            fuori |= (giorni >= terzo - pd.Timedelta(days=9)) & (giorni <= terzo + pd.Timedelta(days=2))
    return fuori


def relativo(v: str) -> pd.DataFrame:
    """Indice = giorno; colonne volume, valido, rel (NaN se il giorno non è valido o manca storia)."""
    d = pd.read_csv(QUI / f"volumi_{v}.csv", parse_dates=["giorno"]).set_index("giorno").sort_index()
    d = d[~d.index.duplicated()]
    d = d[d.index.dayofweek < 5]
    vol = d["volume"].astype(float)
    presenti = vol.where(vol > 0).dropna()
    soglia = presenti.rolling(250, min_periods=15).median().shift(1)
    soglia = soglia.reindex(vol.index)
    valido = (~passaggio(vol.index)) & (vol > 0) & (vol >= 0.25 * soglia)
    buoni = vol[valido]
    med = buoni.rolling(20, min_periods=10).median().shift(1)
    return pd.DataFrame({"volume": vol, "valido": valido, "rel": (buoni / med).reindex(vol.index)})


if __name__ == "__main__":
    scarica()
    R = {v: relativo(v) for v in VALUTE}
    for v, d in R.items():
        g = d.index
        print(v, "righe", len(d), g.min().date(), g.max().date(), "doppie", int(g.duplicated().sum()), "vuoti", int(d.volume.isna().sum()),
              "| rel 23/6, 24/6, 9/11:", *[round(float(d.rel.get(pd.Timestamp(x), np.nan)), 2) for x in ("2016-06-23", "2016-06-24", "2016-11-09")])
    t = pd.DataFrame({v: d.rel for v, d in R.items()})
    t = t[(t.index >= "2016-01-01") & ~(((t.index.month == 12) & (t.index.day == 25)) | ((t.index.month == 1) & (t.index.day == 1)))]
    validi, bassi = t.notna().sum(axis=1), (t < 1).sum(axis=1)
    due = bassi >= 2
    print("valide al giorno in media", round(float(validi.mean()), 2))
    print("giorni con almeno due:", due.groupby(t.index.year).sum().to_dict())
    print("valute-giorno:", bassi[due].groupby(t.index[due].year).sum().to_dict())
