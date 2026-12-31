"""Domanda 4: dividendi e frazionamenti dichiarati da Yahoo oggi (elenco degli eventi, non ricavati dai prezzi) contro i file usati; seconda fonte Alpaca dove c'e' in casa. In memoria."""
import json, subprocess, sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import numpy as np, pandas as pd, conto_mio as M
D = M.dati(); cal = D["cal"]; C = cal[(cal >= M.INI) & (cal <= M.FIN)]
for s in M.ST:
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1732000000&period2=1797120000&interval=1d&events=div%2Csplit"
    t = subprocess.run(["curl", "-s", "-m", "40", "-A", "Mozilla/5.0", u], capture_output=True, text=True).stdout
    try:
        r = json.loads(t)["chart"]["result"][0]
    except Exception:
        print(s, "Yahoo non risponde:", t[:80]); continue
    idx = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
    cl = pd.Series(r["indicators"]["quote"][0]["close"], index=idx); ad = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], index=idx)
    ev = r.get("events", {}); dv = pd.Series({pd.Timestamp(v["date"], unit="s", tz="UTC").tz_convert("America/New_York").tz_localize(None).normalize(): v["amount"] for v in ev.get("dividends", {}).values()}, dtype=float).sort_index()
    dv.index = pd.DatetimeIndex(dv.index)
    dv = dv[dv.index <= "2026-12-11"]
    d = D["px"][s].reindex(cal); st = d["adjclose"].pct_change() - d["close"].pct_change(); miei = st.index[(st.abs() > 0.0003) & (st.index >= "2024-12-01")]
    print(f"{s}: dividendi dichiarati {len(dv)} (somma {dv.sum():.2f} $), stacchi nei file {len(miei)}, date uguali {sorted(dv[dv.index >= '2024-12-01'].index) == sorted(miei)}; frazionamenti {list(ev.get('splits', {}).values()) or 'nessuno'}; "
          f"chiusura di oggi contro il file: scarto massimo {((cl.reindex(C) / d['close'].reindex(C) - 1).abs()).max():.1e}; rendimento corretto: {((ad.pct_change().reindex(C) - d['adjclose'].pct_change().reindex(C)).abs()).max():.1e}")
def al(f):
    a = pd.read_csv(M.DATI / f, index_col=0); a.index = pd.DatetimeIndex(pd.to_datetime(a.index, utc=True).tz_convert("America/New_York").tz_localize(None)).normalize(); return a["Close"]
for s, f in {"SPY": "alpaca_SPY_1Day_2016-01-01_2026-12-12_all.csv.gz", "QQQ": "alpaca_QQQ_1Day_2016-01-01_2026-12-12_all.csv.gz", "GLD": "alpaca_GLD_1Day_2015-01-01_2026-12-12_all.csv.gz"}.items():
    a = al(f).pct_change(); y = D["ch"][s].pct_change(); g = pd.DatetimeIndex(["2024-12-20", "2024-12-23"])
    print(f"Alpaca contro Yahoo, {s}: giorni oltre 0,05% nel 2025-2026 {int(((a - y).reindex(C).abs() > 5e-4).sum())}, annuo {((1 + a.reindex(C)).prod() ** (252 / 479) - 1) * 100:.2f}% contro {((1 + y.reindex(C)).prod() ** (252 / 479) - 1) * 100:.2f}%; dicembre 2024:", {str(z.date()): (round(float(a[z]) * 100, 2), round(float(y[z]) * 100, 2)) for z in g})
