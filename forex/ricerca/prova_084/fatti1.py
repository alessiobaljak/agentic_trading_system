"""Fatti del mercato, senza rendimenti: quante offerte, quanta quantità e quanta differenza per fascia oraria di New York, rispetto alle 8-12."""
import numpy as np, pandas as pd
from forex.ricerca import offerte

if __name__ == "__main__":
    for c in ("EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "XAGUSD"):
        d = offerte.minuti(c); ny = d.index.tz_localize("UTC").tz_convert("America/New_York"); h, g = np.asarray(ny.hour), np.asarray(ny.dayofweek); d = d[g < 5]; h = h[g < 5]; f = np.select([(h >= 8) & (h < 12), (h >= 12) & (h < 15), (h == 15) | (h == 16), (h >= 17) & (h < 19), (h == 19), (h >= 20) | (h < 2), (h >= 3) & (h < 8)], ["8-12", "12-15", "15-17", "17-19", "19-20", "20-2", "3-8"], "altro")
        q = pd.DataFrame({"cambi": d.n.to_numpy(), "quantità": (d.qa + d.qv).to_numpy(), "differenza": d.dm.to_numpy() * 1e4, "|squilibrio|": d.sq.abs().to_numpy()}).groupby(f).median(); r = q / q.loc["8-12"]; print(c, "minuti", len(d)); print(r.loc[[x for x in ("3-8", "8-12", "12-15", "15-17", "17-19", "19-20", "20-2") if x in r.index]].round(2).T.to_string())
    a = {c: np.log((lambda d: (d.c + d.ac) / 2)(offerte.minuti(c))) for c in ("EURUSD",)}
