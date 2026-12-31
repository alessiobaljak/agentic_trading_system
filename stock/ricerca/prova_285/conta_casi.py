"""Solo conteggio dei casi per le regole della prova 285 (nessun rendimento). Depositi 8-K con la voce 5.06 (la società veicolo smette di essere un guscio)
dalla ricerca a testo intero della SEC, 2016-2024, e quanti hanno una serie di prezzi nel file comune. Al massimo 1 richiesta al secondo."""
import json, time, urllib.request
from pathlib import Path
import pandas as pd
from stock.ricerca.serie_complete import barre

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_285")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
BASE = "https://efts.sec.gov/LATEST/search-index?q=%22Change%20in%20Shell%20Company%20Status%22&forms=8-K&dateRange=custom"


def chiedi(url):
    for giro in range(4):
        time.sleep(1.2 + 3 * giro)
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40))
            if "hits" in d:
                return d["hits"]
        except Exception as e:
            print("errore", type(e).__name__)
    raise SystemExit("ricerca SEC non disponibile")


R = []
for anno in range(2016, 2025):
    da = 0
    while True:
        h = chiedi(f"{BASE}&startdt={anno}-01-01&enddt={anno}-12-31&from={da}")
        for x in h["hits"]:
            s = x["_source"]
            if "5.06" in (s.get("items") or []):
                R.append((int(s["ciks"][0]), s["file_date"]))
        da += 100
        if da >= h["total"]["value"] or not h["hits"]:
            break
e = pd.DataFrame(R, columns=["cik", "data"]).assign(data=lambda t: pd.to_datetime(t.data)).sort_values("data").drop_duplicates("cik")
e.to_csv(QUI / "eventi_506.csv", index=False)
print("società con 5.06 per anno:", e.data.dt.year.value_counts().sort_index().to_dict())

# serie di prezzi: simbolo di oggi o dei moduli, tramite il legame comune
L = pd.read_parquet("/home/user/agentic_trading_system/stock/ricerca/dati/legame_serie.parquet")
x = e.merge(L[["col", "cik", "tipo"]].drop_duplicates(["col", "cik"]), on="cik")
B = barre(["col", "data", "c_r", "dollari"])
B = B[B.col.isin(set(x.col))]
trovati = []
for r in x.itertuples():
    s = B[(B.col == r.col) & (B.data > r.data)].head(5)
    if len(s) == 5:
        p = B[(B.col == r.col) & (B.data <= s.data.iloc[-1])].tail(5)
        trovati.append((r.cik, r.data, p.c_r.iloc[-1] >= 5, p.dollari.median() >= 1e6))
t = pd.DataFrame(trovati, columns=["cik", "data", "prezzo5", "scambi"]).drop_duplicates("cik")
print("con serie di prezzi per anno:", t.data.dt.year.value_counts().sort_index().to_dict())
t2 = t[t.prezzo5 & t.scambi]
print("anche prezzo da 5 $ e scambi da 1 milione al giorno:", t2.data.dt.year.value_counts().sort_index().to_dict())
