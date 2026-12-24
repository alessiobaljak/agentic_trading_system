"""Barre al minuto non aggiustate 9:20-9:36 dei 500 titoli del mese, una richiesta (o più pagine) al giorno. Uso: python3 -m stock.ricerca.prova_168.scarica 2016-02-01 2024-12-31 univ.csv"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.scarica_opzioni import chiedi, NY
CART = Path(__file__).resolve().parents[1] / "dati" / "p168"


def giorno(a):
    g, S = a; dest = CART / f"{g:%Y-%m-%d}.parquet"
    if dest.exists(): return
    da, fi = (pd.Timestamp(f"{g:%Y-%m-%d} {h}", tz=NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for h in ("09:20", "09:35"))
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(S), timeframe="1Min", start=da, end=fi, limit=10000, adjustment="raw", feed="sip")
        if tok: p["page_token"] = tok
        j = chiedi("v2/stocks/bars", p); base = pd.Timestamp(da)
        for s, L in (j.get("bars") or {}).items(): R += [(s, int((pd.Timestamp(x["t"]) - base).total_seconds() // 60) + 560, x["vw"], x["v"], x["o"], x["l"], x["h"]) for x in L]
        tok = j.get("next_page_token")
        if not tok: break
    pd.DataFrame(R, columns=["sim", "min", "vw", "v", "o", "l", "h"]).astype({"min": "int16", "vw": "float32", "o": "float32", "l": "float32", "h": "float32"}).to_parquet(dest)


def main(i, f, universo=None):
    from stock.ricerca import dati_comuni as dc
    CART.mkdir(parents=True, exist_ok=True); u = dc.universo_mensile(500) if universo is None else pd.read_csv(universo, dtype={"simbolo": str}, keep_default_na=False)
    u["m"] = pd.to_datetime(u["mese"]).dt.to_period("M"); U = {m: x["simbolo"].tolist() for m, x in u.groupby("m")}
    cal = pd.read_csv(CART.parent / ("SPY.csv" if f <= "2024-12-31" else "p40c_yahoo_SPY.csv"), index_col=0, parse_dates=True).index; G = [g for g in cal if pd.Timestamp(i) <= g <= pd.Timestamp(f) and g.to_period("M") in U]; t0 = time.time()
    with ThreadPoolExecutor(5) as ex:
        for n, _ in enumerate(ex.map(giorno, [(g, U[g.to_period("M")]) for g in G])):
            if n % 100 == 0: print(n, len(G), round(time.time() - t0), flush=True)
    print("fatto", round(time.time() - t0))


if __name__ == "__main__": main(*sys.argv[1:])
