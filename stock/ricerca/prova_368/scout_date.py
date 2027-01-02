"""Solo prima e ultima data (fino al 2024) e buchi dei file di contesto: nessun valore stampato."""
import pandas as pd

D = "/home/user/agentic_trading_system/stock/ricerca/dati"
for f in ("SPY.csv", "p34_yahoo_VIX.csv", "p34_yahoo_VIX3M.csv", "p61_fred_DTB3.csv"):
    x = pd.read_csv(f"{D}/{f}")
    d = pd.to_datetime(x.iloc[:, 0])
    s = x[(d >= "2016-01-01") & (d <= "2024-12-31")]
    print(f, d.min().date(), d[d <= "2024-12-31"].max().date(), "righe 2016-2024", len(s), "celle vuote", int(s.isna().sum().sum()), list(x.columns)[:3])
