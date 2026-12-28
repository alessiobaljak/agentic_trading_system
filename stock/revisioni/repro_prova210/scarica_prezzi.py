"""Revisione della prova 210: prezzi scaricati di nuovo, con codice del revisore. Niente dopo il 31/12/2024.
Yahoo: chiusura corretta per i frazionamenti, chiusura rettificata, dividendi e frazionamenti, 2006-2024.
Alpaca: barre giornaliere grezze (feed sip) con la data `asof` dentro la finestra dell'offerta."""
import json, time
from pathlib import Path
import pandas as pd, requests
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p210_revisione/prezzi")
FINE = pd.Timestamp("2024-12-31")
Y = ["SPY", "MCD", "CMG", "HAL", "KBR", "PG", "SJM", "PFE", "ZTS", "DHR", "NTCT", "GE", "SYF", "BAX", "LMT", "LDOS", "COTY", "FTV", "LLY", "ELAN", "NVST", "MCK", "ECL",
     "IFF", "MMM", "NEOG", "JNJ", "KVUE", "CMI", "ATMU", "DD", "OLN", "OUT", "BMY", "MDLZ", "PPG", "L"]
# simbolo, inizio, fine, asof
A = [("BAX", "2016-04-01", "2016-06-30", "2016-05-10"), ("BXLT", "2016-04-01", "2016-06-10", "2016-05-10"), ("LMT", "2016-06-20", "2016-09-30", "2017-01-10"),
     ("LDOS", "2016-06-20", "2016-09-30", "2016-08-10"), ("PG", "2016-08-15", "2016-11-10", "2016-09-15"), ("COTY", "2016-08-15", "2016-11-10", "2016-09-15"),
     ("CBS", "2017-10-02", "2017-12-29", "2017-11-10"), ("ETM", "2017-10-02", "2017-12-29", "2017-11-10"), ("FTV", "2018-08-10", "2018-11-10", "2018-09-10"),
     ("AIMC", "2018-08-10", "2018-11-10", "2018-09-10"), ("LLY", "2019-01-20", "2019-04-20", "2019-03-01"), ("ELAN", "2019-01-20", "2019-04-20", "2019-03-01"),
     ("DHR", "2019-11-01", "2020-01-31", "2019-12-10"), ("NVST", "2019-11-01", "2020-01-31", "2019-12-10"), ("MCK", "2020-01-20", "2020-04-30", "2020-03-02"),
     ("CHNG", "2020-01-20", "2020-04-30", "2020-03-02"), ("ECL", "2020-04-15", "2020-07-31", "2020-05-20"), ("APY", "2020-04-15", "2020-07-31", "2020-05-20"),
     ("CHX", "2020-04-15", "2020-07-31", "2020-06-20"), ("DD", "2020-12-15", "2021-03-15", "2021-01-15"), ("IFF", "2020-12-15", "2021-03-15", "2021-01-15"),
     ("MMM", "2022-07-20", "2022-10-20", "2022-08-20"), ("NEOG", "2022-07-20", "2022-10-20", "2022-08-20"), ("JNJ", "2023-07-10", "2023-10-10", "2023-08-10"),
     ("KVUE", "2023-07-10", "2023-10-10", "2023-08-10"), ("CMI", "2024-02-01", "2024-05-01", "2024-03-01"), ("ATMU", "2024-02-01", "2024-05-01", "2024-03-01")]


def yahoo(s):
    f = D / f"y_{s}.csv"
    if f.exists():
        return len(pd.read_csv(f))
    import yfinance as yf
    d = yf.download(s, start="2006-01-01", end="2025-01-01", auto_adjust=False, actions=True, progress=False, multi_level_index=False)
    d.index = pd.to_datetime(d.index).tz_localize(None).normalize()
    d = d[d.index <= FINE]
    if not len(d):
        return 0
    d.to_csv(f, index_label="data"); time.sleep(1.5)
    return len(d)


def alpaca(s, a, b, asof):
    f = D / f"a_{s}_{a}.csv"
    if f.exists():
        return len(pd.read_csv(f))
    r = requests.get(f"https://data.alpaca.markets/v2/stocks/{s}/bars", timeout=60, params=dict(timeframe="1Day", start=a, end=b, limit=10000, adjustment="raw", feed="sip", asof=asof))
    if r.status_code != 200:
        return f"errore {r.status_code} {r.text[:80]}"
    d = pd.DataFrame(r.json().get("bars") or [])
    if not len(d):
        return 0
    d["data"] = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
    d = d[d.data <= "2024-12-31"]
    d[["data", "o", "h", "l", "c", "v"]].to_csv(f, index=False); time.sleep(0.3)
    return len(d)


if __name__ == "__main__":
    print({s: yahoo(s) for s in Y}); print({s + a[:4]: alpaca(s, a, b, c) for s, a, b, c in A})
