"""Scarica i dati per il confronto del 28/12/2026 (solo GET di dati di mercato). Uso: python3 scarica.py CARTELLA"""
import io, sys, json, time, requests, pandas as pd
D = sys.argv[1]; UA = {"User-Agent": "Mozilla/5.0"}; NY = "America/New_York"
def yahoo(s, nome):
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}", params={"period1": int(pd.Timestamp("2021-01-01").timestamp()),
        "period2": int(time.time()), "interval": "1d", "events": "div"}, headers=UA, timeout=60); r.raise_for_status()
    x = r.json()["chart"]["result"][0]; q = x["indicators"]["quote"][0]
    i = pd.to_datetime(x["timestamp"], unit="s", utc=True).tz_convert(NY).tz_localize(None).normalize()
    pd.DataFrame({"Open": q["open"], "Close": q["close"], "Adj": x["indicators"]["adjclose"][0]["adjclose"]}, index=i).to_csv(f"{D}/y_{nome}.csv", index_label="d")
    ev = x.get("events", {}).get("dividends", {})
    print(nome, "dividendi dicembre:", [(str(pd.Timestamp(v["date"], unit="s").date()), v["amount"]) for v in ev.values() if v["date"] > pd.Timestamp("2026-12-01").timestamp()])
def prova(f, nome):
    try: f()
    except Exception as e: print("ERRORE", nome, str(e)[:200])
for s, n in [("SPY","SPY"),("IEF","IEF"),("QQQ","QQQ")]: prova(lambda: yahoo(s, n), n)
for s in ("VIX9D","VIX"):
    prova(lambda: open(f"{D}/cboe_{s}.csv","w").write(requests.get(f"https://cdn-api.cboe.com/api/global/us_indices/daily_prices/{s}_History.csv",timeout=60).text), s)
prova(lambda: open(f"{D}/dix.csv","w").write(requests.get("https://squeezemetrics.com/monitor/static/DIX.csv",timeout=60).text), "DIX")
def alp(url, par):
    r = requests.get("https://data.alpaca.markets" + url, params=par, timeout=90)
    if r.status_code == 429: time.sleep(5); return alp(url, par)
    r.raise_for_status(); return r.json()
def barre(sim, tf, da, a, adj, feed="sip"):
    out, tok = [], None
    while True:
        p = {"symbols": ",".join(sim), "timeframe": tf, "start": da, "end": a, "limit": 10000, "adjustment": adj, "feed": feed}
        if tok: p["page_token"] = tok
        j = alp("/v2/stocks/bars", p)
        for s, bb in (j.get("bars") or {}).items():
            out += [{"s": s, "t": b["t"], "o": b["o"], "c": b["c"], "v": b["v"]} for b in bb]
        tok = j.get("next_page_token")
        if not tok: return pd.DataFrame(out)
def etf():
    for adj in ("raw", "all"):
        barre(["SPY","IEF"], "1Day", "2026-12-01", "2026-12-26", adj).to_csv(f"{D}/a_etf_{adj}.csv", index=False)
    for g, h in [("2026-12-21","20:33"),("2026-12-22","20:32"),("2026-12-23","20:33"),("2026-12-24","17:33")]:
        barre(["SPY"], "1Min", f"{g}T{h}:00Z", f"{g}T{h}:59Z", "raw").to_csv(f"{D}/min_{g}.csv", index=False)
prova(etf, "alpaca etf")
def tredici():
    u = pd.read_csv("/home/user/agentic_trading_system/stock/paper/universo_13.csv", keep_default_na=False)
    sim = sorted(u.simbolo.unique()); pezzi = [barre(sim[i:i+50], "1Day", "2025-06-01", "2026-12-25", "all") for i in range(0, len(sim), 50)]
    pd.concat(pezzi).to_csv(f"{D}/a_13.csv.gz", index=False); print("13 barre", sum(map(len, pezzi)))
prova(tredici, "13")
def corp():
    j = alp("/v1/corporate-actions", {"symbols": "SPY,IEF", "types": "cash_dividend", "start": "2026-12-01", "end": "2026-12-31"})
    print("alpaca dividendi:", json.dumps(j.get("corporate_actions"))[:900])
prova(corp, "corporate")
def fred():
    import subprocess
    o = subprocess.run(["curl","-sS","-f","-L","--http1.1","--retry","3","https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=2026-11-01"],capture_output=True,text=True,timeout=120)
    open(f"{D}/dtb3.csv","w").write(o.stdout); print("DTB3 righe", len(o.stdout.split()), o.stderr[:100])
prova(fred, "fred")
