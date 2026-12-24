"""Barre da 5 minuti dei 22 fondi della prova 166. Uso: python3 -m stock.ricerca.prova_166.scarica 2016-01-01 2024-12-31"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi, NY
FONDI = "SPY QQQ IWM DIA XLK XLF XLE XLV XLI XLY XLP XLU SMH TLT IEF HYG GLD SLV USO EEM EFA FXI".split()
CART = Path(__file__).resolve().parents[1] / "dati" / "p166"


def uno(a):
    s, i, f = a; dest = CART / f"{s}_{i}_{f}.parquet"
    if dest.exists(): return s
    R, tok = [], None
    while True:
        p = dict(symbols=s, timeframe="5Min", start=i, end=f + "T23:59:00Z", limit=10000, adjustment="all", feed="sip")
        if tok: p["page_token"] = tok
        j = chiedi("v2/stocks/bars", p); R += [(x["t"], x["o"], x["h"], x["l"], x["c"], x["vw"], x["v"]) for x in (j.get("bars") or {}).get(s, [])]; tok = j.get("next_page_token")
        if not tok: break
    d = pd.DataFrame(R, columns=["t", "o", "h", "l", "c", "vw", "v"]); t = pd.to_datetime(d["t"], utc=True).dt.tz_convert(NY); d["g"] = t.dt.tz_localize(None).dt.normalize(); d["min"] = (t.dt.hour * 60 + t.dt.minute).astype("int16")
    d[(d["min"] >= 570) & (d["min"] < 960)].drop(columns="t").reset_index(drop=True).to_parquet(dest); return s


if __name__ == "__main__":
    CART.mkdir(parents=True, exist_ok=True); i, f = sys.argv[1:3]; t0 = time.time()
    P = [(s, f"{a}-01-01" if f"{a}-01-01" > i else i, f"{a}-12-31" if f"{a}-12-31" < f else f) for a in range(int(i[:4]), int(f[:4]) + 1) for s in FONDI]
    with ThreadPoolExecutor(3) as ex:
        for n, s in enumerate(ex.map(uno, P)):
            if n % 22 == 21: print(n + 1, len(P), round(time.time() - t0), flush=True)
