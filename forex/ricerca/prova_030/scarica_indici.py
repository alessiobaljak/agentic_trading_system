"""Indici di borsa giornalieri (chiusure) per la prova 030, fino al 31 dicembre 2024. Una richiesta al secondo."""
import json, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd

OUT = Path(__file__).parents[1] / "dati" / "p030"
INDICI = {"USD": "^GSPC", "EUR": "^STOXX50E", "GBP": "^FTSE", "JPY": "^N225", "CHF": "^SSMI", "AUD": "^AXJO", "NZD": "^NZ50",
          "CAD": "^GSPTSE", "SEK": "^OMX", "NOK": "OBX.OL", "DKK": "^OMXC25", "MXN": "^MXX", "HKD": "^HSI", "SGD": "^STI",
          "TRY": "XU100.IS", "ZAR": "^J200.JO"}
P1 = int(pd.Timestamp("2014-11-01", tz="UTC").timestamp()); P2 = int(pd.Timestamp("2025-01-01", tz="UTC").timestamp())


def scarica(valuta: str, simbolo: str) -> pd.Series:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(simbolo)}?period1={P1}&period2={P2}&interval=1d"
    r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60))["chart"]["result"][0]
    date = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
    s = pd.Series(r["indicators"]["quote"][0]["close"], index=date, name="c", dtype=float).dropna()
    return s[(s.index < "2025-01-01") & (s > 0) & ~s.index.duplicated(keep="last")].sort_index()


if __name__ == "__main__":
    for v, s in INDICI.items():
        f = OUT / f"indice_{v}.csv"
        if not f.exists():
            try:
                x = scarica(v, s); x.rename_axis("data").to_csv(f)
            except Exception as e:
                print(v, s, "errore", type(e).__name__, str(e)[:80]); continue
            time.sleep(1.2)
        x = pd.read_csv(f, index_col=0, parse_dates=True)["c"]
        g = x.index.to_series().diff().dt.days; r = x.pct_change()
        print(v, len(x), x.index[0].date(), x.index[-1].date(), "buco_max", int(g.max()), "al", g.idxmax().date(), "salto_max", round(float(r.abs().max()), 3), r.abs().idxmax().date())
