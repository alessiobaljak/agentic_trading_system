"""Punto 1: l'ora che manca la domenica del cambio d'ora europeo (dal 2019) è un buco vero o l'orologio della fonte che salta in ritardo? Se il salto è dell'orologio, il prezzo prima e dopo il buco è quasi uguale.
python3 -m forex.revisioni.repro.strumenti_domenica_marzo"""
import numpy as np, pandas as pd
from pathlib import Path
from forex.ricerca.coppie import TUTTE
D = Path("forex/ricerca/dati/minuti"); R = []
for a in range(2016, 2025):
    g = pd.date_range(f"{a}-03-01", f"{a}-03-31"); s = g[g.dayofweek == 6]; o = pd.date_range(f"{a}-10-01", f"{a}-11-10"); so = o[o.dayofweek == 6]
    for c in TUTTE:
        d = pd.read_parquet(D / f"{c}_{a}.parquet").astype(float); ny = d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); d.index = ny
        for nome, e in (("marzo Stati Uniti", s[1]), ("marzo Europa", s[-1]), ("ottobre Europa", so[so.month == 10][-1]), ("novembre Stati Uniti", so[so.month == 11][0])):
            k = d.loc[e + pd.Timedelta(hours=16):e + pd.Timedelta(hours=28)]
            if len(k) < 200: continue
            df = k.index.to_series().diff().dt.total_seconds() / 60; j = df.iloc[1:].idxmax(); v = df[j]; p = k.index.get_loc(j); dopo = k.iloc[p:].copy(); u1 = k.c.diff().abs()[df == 1].median(); h1 = (k.c - k.c.shift(60)).abs().median()
            R.append(dict(anno=a, quale=nome, c=c, apre=k.index[0].hour * 60 + k.index[0].minute, buco=v, quando=j.strftime("%H:%M"), salto=abs(k.o.iloc[p] - k.c.iloc[p - 1]), un_minuto=u1, un_ora=h1))
r = pd.DataFrame(R); r["in_ore"] = r.salto / r.un_ora; r["in_minuti"] = r.salto / r.un_minuto
t = r.groupby(["quale", "anno"]).agg(apre=("apre", "median"), apre_dopo_18=("apre", lambda v: int((v >= 1078).sum())), coppie=("c", "size"), con_buco_1h=("buco", lambda v: int(((v >= 55) & (v <= 75)).sum())), quando=("quando", lambda v: v.mode()[0])); print(t.to_string())
b = r[(r.buco >= 55) & (r.buco <= 75)]; print("salto del prezzo attraverso il buco di un'ora, in volte la mossa tipica di un minuto e di un'ora"); print(b.groupby("quale")[["in_minuti", "in_ore"]].median().round(2).join(b.groupby("quale").size().rename("casi")).to_string())
# confronto: la stessa misura su un'ora vera qualunque (19:00-20:00 delle domeniche di febbraio)
q = []
for c in TUTTE[:24]:
    d = pd.read_parquet(D / f"{c}_2022.parquet").astype(float); d.index = d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    for e in pd.date_range("2022-01-09", "2022-03-06", freq="W-SUN"):
        k = d.loc[e + pd.Timedelta(hours=17):e + pd.Timedelta(hours=28)]; x, y = k.loc[:e + pd.Timedelta(hours=18, minutes=59)], k.loc[e + pd.Timedelta(hours=20):]
        if len(x) and len(y): q.append((abs(y.o.iloc[0] - x.c.iloc[-1]) / k.c.diff().abs().median(), abs(y.o.iloc[0] - x.c.iloc[-1]) / (k.c - k.c.shift(60)).abs().median()))
q = np.array(q); print("un'ora vera tolta apposta (18:59-20:00, altre domeniche): in minuti", np.nanmedian(q[:, 0]).round(2), "in ore", np.nanmedian(q[:, 1]).round(2), "casi", len(q))
print(r[(r.quale == "ottobre Europa") & (r.anno == 2024)].groupby(["apre", "quando"]).c.agg(lambda v: " ".join(v)[:200]).to_string())
