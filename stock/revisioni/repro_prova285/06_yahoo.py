"""4 bis. Seconda fonte dei prezzi (Yahoo, giorni fino al 31/12/2024): la resa del corto di ogni operazione aperta, dal primo giorno in chiusura all'uscita. Niente dopo il 2024."""
import sys, time
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285")
import numpy as np, pandas as pd, requests
import motore as M

e, B, A, f, S = M.prepara()
r, info, ops = M.conto(f, S)
OGGI = {"CDEV": "PR", "PRM": "PRM", "VIEW": "VIEW", "SKIN": "SKIN", "MPLN": "CTEV", "KERN": "ABTC", "CMPO": "GPGI", "STEM": "STEM", "HLBZ": "MCOM"}
fine = int(pd.Timestamp("2025-01-01").timestamp()); R, senza = [], []
for x in ops.sort_values("pnl", key=abs, ascending=False).itertuples():
    ok = False
    for sim in dict.fromkeys([OGGI.get(x.sim, x.sim), x.sim]):
        time.sleep(1.0)
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{sim}?period1={int((M.K[x.i] - pd.Timedelta('5D')).timestamp())}&period2={min(fine, int((M.K[x.x] + pd.Timedelta('1D')).timestamp()))}&interval=1d&events=div,splits"
        try:
            j = requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).json()["chart"]["result"][0]
            y = pd.Series(j["indicators"]["adjclose"][0]["adjclose"], index=pd.to_datetime(j["timestamp"], unit="s").normalize()).dropna()
        except Exception:
            continue
        y = y[~y.index.duplicated()]
        if M.K[x.i] in y.index and M.K[x.x] in y.index:
            s = S[x.cik]; z = pd.Series(s["c"] * s["f"], index=M.K)
            a = z[M.K[x.x]] / z[M.K[x.i]] - 1; b = y[M.K[x.x]] / y[M.K[x.i]] - 1
            g = y.index.intersection(M.K[x.i: x.x + 1]); d = (z[g].pct_change() - y[g].pct_change()).abs()
            R.append((x.sim, sim, round(x.pnl), round(a, 3), round(b, 3), round(a - b, 3), int((d > .03).sum()), len(g))); ok = True; break
    if not ok:
        senza.append(x.sim)
t = pd.DataFrame(R, columns=["sim", "yahoo", "pnl", "alpaca", "yahoo_resa", "diff", "giorni_oltre_3pt", "giorni"])
pd.set_option("display.width", 200); pd.set_option("display.max_rows", 200)
print("operazioni trovate anche su Yahoo", len(t), "su", len(ops), "| quota del guadagno in valore assoluto", round(t.pnl.abs().sum() / ops.pnl.abs().sum(), 2), "| differenza della resa oltre 2 punti", int((t["diff"].abs() > .02).sum()))
print(t[(t["diff"].abs() > .02) | (t.giorni_oltre_3pt > 0)].to_string()); print(t.head(25).to_string()); print("senza:", senza)
