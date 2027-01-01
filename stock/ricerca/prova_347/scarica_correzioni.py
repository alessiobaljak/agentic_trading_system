"""Prova 347: per le serie il cui simbolo oggi è di un'altra società (chiusure di Alpaca senza `asof` lontane da quelle di casa) si richiedono aste e barre con `asof`."""
import pandas as pd
from stock.ricerca.prova_347.scarica import pagine, P
from stock.ricerca.scarica_aste import scegli

DA_RIFARE = {"AM~287": ("AM", "2019-03-11"), "SPB~5182": ("SPB", "2018-07-01"), "WES~5979": ("WES", "2019-02-26")}

if __name__ == "__main__":
    (P / "correzioni").mkdir(exist_ok=True)
    for col, (s, quando) in DA_RIFARE.items():
        f = P / "correzioni" / f"{col}.parquet"
        if f.exists():
            continue
        base = dict(symbols=s, start="2016-01-01", end=quando + "T23:59:00Z", limit=10000, feed="sip", asof=quando)
        a = pd.DataFrame([(r["d"], scegli(r.get("o"))[0]) for j in pagine("v2/stocks/auctions", base, "auctions") for L in j.values() for r in L], columns=["g", "ap"])
        b = pd.DataFrame([(r["t"][:10], r["o"], r["l"], r["c"]) for j in pagine("v2/stocks/bars", dict(base, timeframe="1Day", adjustment="raw"), "bars") for L in j.values() for r in L], columns=["g", "o", "l", "c"])
        a.merge(b, on="g", how="outer").to_parquet(f)
        print(col, len(a), len(b))
