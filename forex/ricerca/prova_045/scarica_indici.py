"""Scarica le chiusure giornaliere degli indici di borsa (Yahoo) fino al 31/12/2024 nella cartella dei dati della prova."""
import json, time, urllib.request, urllib.parse
from pathlib import Path
import pandas as pd

FUORI = Path(__file__).resolve().parents[1] / "dati" / "p045" / "indici"
SIMBOLI = {"USD": "^GSPC", "EUR": "^STOXX50E", "GBP": "^FTSE", "JPY": "^N225", "CHF": "^SSMI", "AUD": "^AXJO", "NZD": "^NZ50", "CAD": "^GSPTSE",
           "SEK": "^OMX", "NOK": "OBX.OL", "MXN": "^MXX", "SGD": "^STI", "ZAR": "^J200.JO", "DKK": "^OMXC25", "HKD": "^HSI", "TRY": "XU100.IS"}
for valuta, s in SIMBOLI.items():
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=1414800000&period2=1735689600&interval=1d"
    r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60))["chart"]["result"][0]
    fuso = r["meta"]["exchangeTimezoneName"]
    giorno = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(fuso).tz_localize(None).normalize()
    d = pd.DataFrame({"giorno": giorno, "chiusura": r["indicators"]["quote"][0]["close"]}).dropna()
    d = d[d.giorno <= "2024-12-31"].drop_duplicates("giorno", keep="last").sort_values("giorno")
    d.to_csv(FUORI / f"{valuta}.csv", index=False)
    print(valuta, s, fuso, len(d), d.giorno.min().date(), d.giorno.max().date())
    time.sleep(1.5)
