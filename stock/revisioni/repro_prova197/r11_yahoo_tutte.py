"""11. Tutte le posizioni di V0 e V1 con i prezzi di Yahoo (apertura di g+1 su chiusura di g, dividendi compresi) al posto delle aste, dove Yahoo risponde."""
import json, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from base import *
R = pd.read_pickle("/tmp/claude-0/s/783908924507/scratchpad/r3.pkl"); S = sorted({s for f in R.values() for s in f.sim.unique()}); print(len(S), flush=True)
def yahoo(s):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{s.split('~')[0]}?period1=1514000000&period2=1797100000&interval=1d&events=div%2Csplit"
    for k in range(2):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=8))["chart"]["result"][0]; q = j["indicators"]["quote"][0]; off = j["meta"]["gmtoffset"]; t = pd.to_datetime(np.array(j["timestamp"]) + off, unit="s").normalize(); d = pd.DataFrame({"o": q["open"], "c": q["close"]}, index=t); d["div"] = 0.0
            for e in (j.get("events", {}).get("dividends", {}) or {}).values(): d.loc[d.index == pd.to_datetime(e["date"] + off, unit="s").normalize(), "div"] = e["amount"]
            d = d[~d.index.duplicated()]; d["r"] = ((d.o + d["div"]) / d.c.shift(1) - 1).shift(-1); return d.r.astype("float32")
        except Exception: time.sleep(.4)
    return None
C = {}
with ThreadPoolExecutor(5) as ex:
    for n, (s, d) in enumerate(zip(S, ex.map(yahoo, S))):
        if d is not None: C[s] = d
        if n % 300 == 0: print(n, len(C), flush=True)
for (et, v), f in R.items():
    f = f.reset_index(drop=True); yy = np.array([C[s].get(g, np.nan) if s in C else np.nan for s, g in zip(f.sim, f.g)], float); f["yy"] = yy; f["y1"] = f.y.where(~((f.sim == "BHVN") & (f.g == "2022-10-03")), 0.0); diff = f.y1 - f.yy; buono = f.yy.notna() & (diff.abs() < .05); f["mix"] = np.where(buono, f.yy, f.y1); x0, _ = conto(f, f, 10, y="y1"); x1, _ = conto(f, f, 10, y="mix"); dl = (f.lato * diff)[buono]
    print(f"{et} {v}: Yahoo risponde per {100*f.yy.notna().mean():.0f}% delle posizioni; lontane oltre 5 punti {int((diff.abs() >= .05).sum())}; aste meno Yahoo nel nostro verso {1e4*dl.mean():+.2f} pb a posizione (errore {1e4*dl.std()/len(dl)**.5:.2f}); conto con le aste {riga(x0)}, con Yahoo dove c'e' {riga(x1)}", flush=True)
    z = f[(diff.abs() >= .05)]; print("   ", [(str(a.g.date()), a.sim, int(a.lato), round(a.y1, 3), round(a.yy, 3)) for a in z.itertuples()][:14])
