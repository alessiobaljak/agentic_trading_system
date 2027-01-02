"""Prova 357: per ogni candidato, le barre giornaliere dal 2016 fino a 60 giorni dopo il modulo (solo per contare: primo giorno, prezzo, scambi). Solo lettura, 27 richieste al minuto al massimo."""
import time
from pathlib import Path
import pandas as pd
import requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p357/tmp")
URL = "https://data.alpaca.markets/v2/stocks/bars"
ultima = [0.0]


def chiedi(par):
    for k in range(20):
        time.sleep(max(0, 2.2 - (time.time() - ultima[0])))
        ultima[0] = time.time()
        r = requests.get(URL, params=par, timeout=90)
        if r.status_code == 200:
            return r.json(), 200
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10 + k)
            continue
        return r.text[:200], r.status_code
    raise RuntimeError("troppi tentativi")


a = pd.read_parquet(QUI / "candidati.parquet")
a = a[a.sim != ""]
a["mese"] = a.giorno.dt.to_period("M")
righe, scartati = [], []
for m, x in a.groupby("mese"):
    f = QUI / f"barre_{m}.parquet"
    if f.exists():
        continue
    asof = (m.end_time + pd.Timedelta(45, "D")).strftime("%Y-%m-%d")
    fine = min(m.end_time + pd.Timedelta(60, "D"), pd.Timestamp("2024-12-31")).strftime("%Y-%m-%d")
    S = sorted(set(x.sim))
    R, tok = [], None
    while True:
        par = dict(symbols=",".join(S), timeframe="1Day", start="2016-01-01", end=fine, limit=10000, adjustment="raw", feed="sip", asof=asof)
        if tok:
            par["page_token"] = tok
        j, st = chiedi(par)
        if st != 200:
            print(m, st, j)
            break
        for s, L in (j.get("bars") or {}).items():
            R += [(s, b["t"][:10], b["o"], b["c"], b["v"], b.get("vw") or b["c"]) for b in L]
        tok = j.get("next_page_token")
        if not tok:
            break
    pd.DataFrame(R, columns=["sim", "g", "o", "c", "v", "vw"]).to_parquet(f, index=False)
print("fatto", len(list(QUI.glob("barre_*.parquet"))), "mesi")
