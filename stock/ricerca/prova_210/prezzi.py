"""Prova 210: prezzi. 2006-2015 da Yahoo (con i frazionamenti), 2016-2024 da Alpaca. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_210.prezzi yahoo|alpaca"""
import csv, sys, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
D = QUI.parent / "dati" / "p210"
YAHOO = ["SPY", "MCD", "CMG", "HAL", "KBR", "MET", "RGA", "PG", "SJM", "PFE", "ZTS", "DHR", "NTCT", "GE", "SYF", "WY", "TPH"]


def yahoo(s):
    f = D / f"y_{s}.csv"
    if not f.exists():
        import yfinance as yf
        d = yf.Ticker(s).history(start="2006-01-01", end="2025-01-01", auto_adjust=False, actions=True)
        if not len(d):
            raise RuntimeError(f"Yahoo senza dati: {s}")
        d.index = d.index.tz_localize(None).normalize()
        vault.taglia(d).to_csv(f)
        time.sleep(2)
    d = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True))
    sp = d["Stock Splits"].where(d["Stock Splits"] > 0, 1.0)
    # fattore di allora: prodotto dei frazionamenti successivi al giorno (fino al 2024)
    d["k"] = sp[::-1].cumprod()[::-1].shift(-1).fillna(1.0)
    return pd.DataFrame({"adj": d.Close, "raw": d.Close * d.k, "tot": d["Adj Close"], "div": d.Dividends, "k": d.k})


def alpaca(simbolo, inizio, fine, asof, agg):
    fine = min(pd.Timestamp(fine), vault.FINE_SVILUPPO).strftime("%Y-%m-%d")
    inizio = max(pd.Timestamp(inizio), pd.Timestamp("2016-01-01")).strftime("%Y-%m-%d")
    f = D / f"a_{simbolo}_{inizio}_{fine}_{asof}_{agg}.csv"
    if not f.exists():
        righe, pagina = [], None
        while True:
            par = {"timeframe": "1Day", "start": inizio, "end": fine, "limit": 10000, "adjustment": agg, "feed": "sip", "asof": asof}
            if pagina:
                par["page_token"] = pagina
            r = requests.get(f"https://data.alpaca.markets/v2/stocks/{simbolo}/bars", params=par, timeout=60)
            if r.status_code == 429:
                time.sleep(3)
                continue
            r.raise_for_status()
            j = r.json()
            righe += j.get("bars") or []
            pagina = j.get("next_page_token")
            if not pagina:
                break
        d = pd.DataFrame(righe, columns=["t", "o", "h", "l", "c", "v", "n", "vw"])
        d.index = pd.to_datetime(pd.to_datetime(d["t"], utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"))
        vault.taglia(d[["c", "v"]]).to_csv(f, index_label="data")
    d = pd.read_csv(f, index_col=0, parse_dates=True)
    return vault.taglia(d[d.v > 0]).c


if __name__ == "__main__":
    for s in YAHOO:
        try:
            d = yahoo(s)
            print(s, len(d), str(d.index[0].date()), str(d.index[-1].date()), "frazionamenti:", sorted({round(x, 3) for x in d.k}))
        except Exception as e:
            print(s, "ERRORE", e)
