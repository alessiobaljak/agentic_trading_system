"""Prova 61, informazione in più sul giorno (nessun prezzo): il dato americano non deve esistere il giorno prima; il bollettino canadese deve portare quella data."""
import io
import sys
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_061")
from controllo_primi import QUI, campione, prendi

usa = can = 0
for _, r in campione().iterrows():
    g = r.giorno
    if r.Currency == "USD":
        v = (g - pd.Timedelta(days=1)).date()
        t = prendi(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=PAYEMS&vintage_date={v}&cosd={(g - pd.Timedelta(days=120)).date()}&coed={g.date()}", f"us_vigilia_{v}.csv")
        prima = pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True).iloc[:, 0].dropna().index[-1]
        dopo = pd.read_csv(QUI / f"us_{g.date()}.csv", index_col=0, parse_dates=True).iloc[:, 0].dropna().index[-1]
        usa += int(dopo > prima)
    else:
        testo = (QUI / f"ca_{g.date()}.html").read_text(encoding="utf-8", errors="replace")
        can += int(f"Released: </strong>{g.date()}" in testo or f"{g.date()}" in testo)
print("americane con il mese nuovo dal giorno stesso e non dalla vigilia:", usa, "su 10; canadesi con la data nel bollettino:", can, "su 10")
