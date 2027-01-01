"""Revisione 028: otto riunioni a caso (seme 28: cinque del 2016-2024, tre del 2013-2015), 72 operazioni con il prezzo d'acquisto e di vendita veri. Nessun prezzo stampato."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from forex.ricerca import spese
from forex.revisioni.repro.p028_conti import T
D = T / "tick"; out = []
G = pd.to_datetime(["2013-07-31", "2014-10-29", "2015-07-29", "2017-11-01", "2018-01-31", "2018-11-08", "2019-07-31", "2024-11-07"])
x = pd.concat([pd.read_parquet(T / "netti_2013.parquet"), pd.read_parquet(T / "netti_2016.parquet")]); x = x[x.data.isin(G)]
def tick(c, t):
    f = D / f"tick_{c}_{t.year}{t.month:02d}.parquet"
    if not f.exists(): return None
    d = pd.read_parquet(f); return d[d.utc.notna()].set_index("utc").sort_index(kind="stable")
for r in x.itertuples():
    a = tick(r.coppia, r.t1); b = a if (r.t1.year, r.t1.month) == (r.t2.year, r.t2.month) else tick(r.coppia, r.t2)
    if a is None or b is None: continue
    w, z = a.loc[r.t1:r.t1 + pd.Timedelta(seconds=59)], b.loc[r.t2:r.t2 + pd.Timedelta(seconds=59)]
    if not len(w) or not len(z): continue
    w, z = w.iloc[0], z.iloc[0]; s = 2e-5; k = 1e-4
    vero = ((z.bid * (1 - s)) / (w.ask * (1 + k) * (1 + s)) - 1 if r.lato == 1 else -(z.ask * (1 + k) * (1 + s) / (w.bid * (1 - s)) - 1) * r.conv) + r.notte
    d = (w.ask / w.bid - 1) if r.lato == 1 else (z.ask / z.bid - 1); q = r.t1 if r.lato == 1 else r.t2
    out.append(dict(coppia=r.coppia, data=r.data, rapporto=abs(z.bid / w.bid / r.rap - 1), vera=d * 1e4, conto=(r.lordo + r.notte - r.netto) * 1e4, netto=r.netto * 1e4, netto_vero=vero * 1e4))
t = pd.DataFrame(out); t["periodo"] = np.where(t.data.dt.year < 2016, "2013-2015", "2016-2024"); print("operazioni", len(t), "rapporto dei prezzi di vendita, scarto massimo", t.rapporto.max())
print(t.groupby("periodo")[["vera", "conto", "netto", "netto_vero"]].mean().round(2)); print(t.groupby("data")[["vera", "conto", "netto", "netto_vero"]].mean().round(2)); print("differenza media fra netto vero e netto della prova, punti base:", round((t.netto_vero - t.netto).mean(), 2), "massima", round((t.netto_vero - t.netto).abs().max(), 2))
