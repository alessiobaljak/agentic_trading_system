"""Punto 5: cosa toglie pulisci, prezzi isolati rimasti, candele ferme, giorni vuoti. python3 -m forex.revisioni.repro.strumenti_prezzi"""
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE
D = Path("forex/ricerca/dati/minuti")
def una(c):
    d = pd.concat([pd.read_parquet(D / f"{c}_{a}.parquet") for a in range(2016, 2025)]); d = d[~d.index.duplicated()].sort_index()
    p = dati.pulisci(d); ny = d.index.tz_localize("UTC").tz_convert("America/New_York"); g, h = ny.dayofweek, ny.hour
    we = ((g == 5) | ((g == 4) & (h >= 17)) | ((g == 6) & (h < 17))); tolti = d[~we].loc[lambda x: ~x.index.isin(p.index)].astype(float)
    f = tolti.assign(c0=c)
    # prezzi isolati rimasti: il minuto si stacca dai due vicini (entro 10 minuti) e torna; in volte la mossa tipica
    x = p; pr, su = x.c.shift(1), x.c.shift(-1); vic = (x.index.to_series().diff() < pd.Timedelta("10min")).to_numpy() & (x.index.to_series().diff(-1).abs() < pd.Timedelta("10min")).to_numpy()
    sale = np.minimum(x.h / np.maximum(pr, su), np.inf) - 1; scende = 1 - x.l / np.minimum(pr, su); st = np.maximum(sale, scende).where(vic, 0)
    ritorno = (su / pr - 1).abs(); iso = st[(st > 0.004) & (ritorno < st * .25)]
    ferme = float((x.h == x.l).mean()); fila = (x.c.diff() == 0) & (x.h == x.l); corsa = fila.groupby((~fila).cumsum()).sum().max()
    gg = dati.giorni(c); cal = dati.calendario(); incoer = int(((x.h < x[["o", "c"]].max(axis=1)) | (x.l > x[["o", "c"]].min(axis=1))).sum())
    return f, pd.DataFrame({"st": iso, "coppia": c}), dict(coppia=c, minuti=len(p), tolti=len(tolti), isolati_04=len(iso), isolati_1=int((iso > .01).sum()), ferme=ferme, corsa_ferma=int(corsa), incoerenti=incoer, giorni=len(gg), fuori_cal=len(gg.index.difference(cal)), mancano=len(cal.difference(gg.index)), sotto_360=int((gg.minuti < 360).sum()), sotto_1000=int((gg.minuti < 1000).sum()))
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex: r = list(ex.map(una, TUTTE))
    t = pd.concat([x[0] for x in r]); i = pd.concat([x[1] for x in r]); s = pd.DataFrame([x[2] for x in r])
    print(s.to_string(index=False)); print("TOLTI", len(t)); print(t.groupby(["c0", t.index.normalize()]).size().sort_values(ascending=False).head(40).to_string())
    O = Path("forex/ricerca/dati/revisione"); O.mkdir(exist_ok=True); t.to_parquet(O / "tolti.parquet"); i.to_parquet(O / "isolati.parquet"); s.to_parquet(O / "prezzi.parquet")
