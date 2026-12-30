"""Prova 257: barre giornaliere di Alpaca (sola lettura) per le serie legate a una societa' non finanziaria e non ancora in casa.
Grezze e corrette, 2015-2024, a gruppi di 100 simboli, al massimo 1 richiesta ogni 1,2 secondi. Le chiavi le aggiunge il proxy: qui non si leggono."""
import glob
import os
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca.legame import legame
from stock.ricerca.simboli import simboli_noti

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = DATI / "p257" / "barre"


def serie_utili():
    """Serie legate, fra i simboli noti, a una societa' che nei conti in casa non e' finanziaria."""
    c = pd.concat([pd.read_parquet(f, columns=["cik", "sic", "filed"]) for f in sorted(glob.glob(str(DATI / "conti" / "20[12]*.parquet")))
                   if Path(f).stem >= "2014q1"]).drop_duplicates()
    s = pd.to_numeric(c.sic, errors="coerce")
    buoni = set(c.cik[~s.between(6000, 6999)])
    L = legame()
    L = L[(L.a >= "2015-06-01") & (L.da <= "2024-12-31") & L.cik.isin(buoni)]
    return sorted(set(L.sim) & set(simboli_noti()))


def mancanti():
    F = set(os.listdir(DATI))
    return [s for s in serie_utili() if not all(f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{a}.csv.gz" in F for a in ("raw", "all"))]


def chiedi(sim, adj):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(sim), "timeframe": "1Day", "start": "2015-01-01", "end": "2024-12-31", "limit": 10000, "adjustment": adj, "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        time.sleep(1.2)
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        if r.status_code == 429:
            time.sleep(10)
            continue
        if r.status_code == 400 and not pagina:
            if len(sim) == 1:
                return []
            m = len(sim) // 2
            return chiedi(sim[:m], adj) + chiedi(sim[m:], adj)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            righe.extend((s, b["t"][:10], b["o"], b["c"], b["v"]) for b in bb)
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    elenco = D / "mancanti.txt"
    if not elenco.exists():
        elenco.write_text("\n".join(mancanti()))
    S = elenco.read_text().split()
    print("da chiedere", len(S), flush=True)
    for i in range(0, len(S), 100):
        for adj in ("raw", "all"):
            f = D / f"{adj}_{i // 100:03d}.parquet"
            if f.exists():
                continue
            d = pd.DataFrame(chiedi(S[i:i + 100], adj), columns=["sim", "g", "o", "c", "v"])
            d = d[d.g <= "2024-12-31"]
            d["g"] = pd.to_datetime(d.g)
            d["sim"] = d.sim.astype("category")
            d[["o", "c"]] = d[["o", "c"]].astype("float32")
            d["v"] = d.v.astype("float64")
            d.to_parquet(f, index=False, compression="zstd")
        print(i // 100, flush=True)
    print("FINITO", flush=True)
