"""Revisione della prova 1, versione B: gli scambi di HistData con i due prezzi, solo attorno alle 8:00, 9:55 e 11:00 di Tokyo (da 6 minuti prima a 12 dopo), 2016-2024.
Tiene l'ora grezza della fonte; i file stanno fuori dal repository.  python3 forex/revisioni/repro/p001_scarica_tick.py CARTELLA"""
import sys, time, fcntl; sys.path.insert(0, "/home/user/agentic_trading_system")
from pathlib import Path
import numpy as np, pandas as pd
from forex.ricerca import scarica as S
FUORI = Path(sys.argv[1]); FUORI.mkdir(exist_ok=True); LUCCHETTO = FUORI / "lucchetto"
CENTRI = [23 * 60, 55, 120]                                                    # minuti del giorno di Greenwich: 8:00, 9:55, 11:00 di Tokyo
for m in (2, 8, 5, 11, 1, 7, 4, 10, 3, 9, 6, 12):
    for y in range(2016, 2025):
        f = FUORI / f"{y}{m:02d}.parquet"
        if f.exists(): continue
        with open(LUCCHETTO, "w") as l:
            fcntl.flock(l, fcntl.LOCK_EX); t0 = time.time()
            b = S._prendi(f"{S.BASE}/tick-data-quotes/usdjpy/{y}/{m}", {"date": y, "datemonth": f"{y}{m:02d}", "platform": "ASCII", "timeframe": "T", "fxpair": "USDJPY"})
            if b is None: print("manca", y, m, flush=True); continue
            d = S._csv(b, ["t", "bid", "ask", "v"], ","); n = len(d); s = d.t.str
            hh = s[9:11].astype(int).to_numpy() * 60 + s[11:13].astype(int).to_numpy(); k = np.zeros(n, bool)
            for spost in (240, 300):
                u = (hh + spost) % 1440
                for c in CENTRI: k |= ((u - c + 6) % 1440) < 18
            d = d[k]; s = d.t.str
            t = pd.to_datetime(s[:15], format="%Y%m%d %H%M%S") + pd.to_timedelta(s[15:18].astype(int), unit="ms")
            pd.DataFrame({"grezza": t.to_numpy(), "bid": d.bid.to_numpy(float), "ask": d.ask.to_numpy(float)}).to_parquet(f)
            print(y, m, n, len(d), round(time.time() - t0, 1), flush=True)
        time.sleep(1.5)
