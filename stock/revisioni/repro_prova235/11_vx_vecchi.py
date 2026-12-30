"""Passo 11: contratti VIX 2004-2015 (Cboe, archivio gratuito) in una cartella di appoggio. Nessun dato dopo il 31/12/2015. Uso: python3 11_vx_vecchi.py <cartella>"""
import warnings; warnings.simplefilter('ignore')
import sys, io, time, requests, pandas as pd
from pathlib import Path
F = Path(sys.argv[1]); F.mkdir(parents=True, exist_ok=True); UA = {"User-Agent": "Mozilla/5.0"}; L = "FGHJKMNQUVXZ"; T = []; esito = {}
def terzo(a, m): x = pd.Timestamp(a, m, 1); return x + pd.Timedelta(days=(4 - x.weekday()) % 7 + 14)
for a in range(2004, 2017):
    for k in range(12):
        if a == 2016 and k > 2: continue
        d = pd.Timestamp(a, k + 1, 1) + pd.offsets.MonthBegin(1); teor = terzo(d.year, d.month) - pd.Timedelta(days=30)
        prove = [f"https://cdn.cboe.com/resources/futures/archive/volume-and-price/CFE_{L[k]}{a%100:02d}_VX.csv"] + [f"https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_{(teor - pd.Timedelta(days=q)).date()}.csv" for q in (0, 1)]
        for u in (prove if a < 2014 else prove[1:] + prove[:1]):
            time.sleep(.15); r = requests.get(u, headers=UA, timeout=30)
            if r.status_code == 200 and "Trade Date" in r.text:
                t = r.text[r.text.index("Trade Date"):]; q = [z.split(",")[:9] for z in t.strip().splitlines()]; x = pd.DataFrame(q[1:], columns=[w.strip() for w in q[0]]); x = x[x["Trade Date"].str.len() > 5]; x[["Open", "High", "Low", "Close", "Settle", "Total Volume"]] = x[["Open", "High", "Low", "Close", "Settle", "Total Volume"]].apply(pd.to_numeric, errors="coerce"); x["Trade Date"] = pd.to_datetime(x["Trade Date"], format="mixed"); x = x[x["Trade Date"] <= "2015-12-31"]
                if len(x): x["contratto"] = f"{a}-{k+1:02d}"; x["teorica"] = teor; T.append(x[["Trade Date", "Open", "High", "Low", "Close", "Settle", "Total Volume", "contratto", "teorica"]]); esito[f"{a}-{k+1:02d}"] = "ok"
                break
        else: esito[f"{a}-{k+1:02d}"] = r.status_code
d = pd.concat(T); d.to_csv(F / "vx_vecchi.csv", index=False); print("contratti", d.contratto.nunique(), d["Trade Date"].min().date(), d["Trade Date"].max().date(), "mancanti", [k for k, x in esito.items() if x != "ok"])
print(d.groupby(d["Trade Date"].dt.year).agg(contratti=("contratto", "nunique"), settle_mediano=("Settle", "median")).T.round(1).to_string())
