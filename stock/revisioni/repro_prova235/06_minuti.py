"""Passo 6: prezzi alle 9:35 e alle 15:50 (apertura delle barre da 5 minuti, Alpaca, prezzi grezzi) di SPY e VIXY, 2016-2024. Uso: python3 06_minuti.py <SPY|VIXY> <cartella>"""
import sys, time, requests, pandas as pd
from pathlib import Path
s, fuori = sys.argv[1], Path(sys.argv[2]); fuori.mkdir(parents=True, exist_ok=True); f = fuori / f"min_{s}.csv"; tok = None; R = []; n = 0
while True:
    p = dict(symbols=s, timeframe="5Min", start="2016-01-04", end="2024-12-31T23:59:00Z", limit=10000, adjustment="raw", feed="sip")
    if tok: p["page_token"] = tok
    time.sleep(.7); r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=p, timeout=90)
    if r.status_code == 429: time.sleep(10); continue
    r.raise_for_status(); j = r.json(); n += 1
    b = pd.DataFrame((j.get("bars") or {}).get(s, []))
    if len(b):
        t = pd.to_datetime(b.t, utc=True).dt.tz_convert("America/New_York"); hm = t.dt.strftime("%H:%M")
        for ora in ("09:30", "09:35", "09:40", "15:50"):
            k = (hm == ora).to_numpy(); R.append(pd.DataFrame({"g": t[k].dt.strftime("%Y-%m-%d"), "ora": ora, "o": b.o[k], "vw": b.vw[k], "v": b.v[k]}))
    tok = j.get("next_page_token")
    if not tok: break
d = pd.concat(R); assert d.g.max() <= "2024-12-31"; d.to_csv(f, index=False); print(s, "pagine", n, "righe", len(d), d.groupby("ora").size().to_dict())
