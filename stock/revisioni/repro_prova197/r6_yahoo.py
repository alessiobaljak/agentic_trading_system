"""6. Notti grandi in mano (oltre il 12%) contro Yahoo (apertura di g+1 su chiusura di g, corretta dei dividendi). Simboli usciti dalla borsa: spesso senza risposta."""
import json, sys, time, urllib.request
from base import *
R = pd.read_pickle("/tmp/claude-0/s/783908924507/scratchpad/r3.pkl"); L = [f.assign(et=et, v=v) for (et, v), f in R.items()]; A = pd.concat(L); g = A[A.y.abs() > .12].groupby(["et", "g", "sim", "lato"]).agg(v=("v", lambda s: "+".join(sorted(s))), y=("y", "first"), ch=("ch0", "first"), pl=("pl", "max")).reset_index(); print(len(g), g.sim.nunique(), flush=True)
def yahoo(s):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1514000000&period2=1797100000&interval=1d&events=div%2Csplit"
    for k in range(2):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=8))["chart"]["result"][0]; q = j["indicators"]["quote"][0]; t = pd.to_datetime(np.array(j["timestamp"]) + j["meta"]["gmtoffset"], unit="s").normalize()
            d = pd.DataFrame({"o": q["open"], "c": q["close"]}, index=t); d["div"] = 0.0
            for e in (j.get("events", {}).get("dividends", {}) or {}).values(): x = pd.to_datetime(e["date"] + j["meta"]["gmtoffset"], unit="s").normalize(); d.loc[d.index == x, "div"] = e["amount"]
            return d[~d.index.duplicated()]
        except Exception as e: err = str(e); time.sleep(.5)
    return err
C = {}; out = []
from concurrent.futures import ThreadPoolExecutor
S = list(g.sim.unique())
with ThreadPoolExecutor(4) as ex:
    for n, (s, d) in enumerate(zip(S, ex.map(lambda s: yahoo(s.split("~")[0]), S))):
        C[s] = d
        if n % 50 == 0: print(n, s, d if isinstance(d, str) else len(d), flush=True)
for r in g.itertuples():
    d = C[r.sim]
    if isinstance(d, str) or r.g not in d.index: out.append(np.nan); continue
    i = d.index.get_loc(r.g); out.append((d.o.iloc[i + 1] + d["div"].iloc[i + 1]) / d.c.iloc[i] - 1 if i + 1 < len(d) else np.nan)
g["yahoo"] = out; g["diff"] = g.y - g.yahoo; g.to_csv("/home/user/agentic_trading_system/stock/revisioni/repro_prova197/r6_yahoo_esito.csv", index=False)
print("trovate", g.yahoo.notna().sum(), "entro 3 punti", (g["diff"].abs() <= .03).sum()); pd.set_option("display.width", 200); pd.set_option("display.max_rows", 300); print(g[(g["diff"].abs() > .03) | (g.yahoo.isna() & (g.y.abs() > .2))].round(3).to_string())
