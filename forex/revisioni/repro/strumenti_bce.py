"""Punto 5: i prezzi contro una fonte indipendente, i cambi di riferimento della Banca centrale europea (14:10-14:15 di Francoforte), 2016-2024. python3 -m forex.revisioni.repro.strumenti_bce"""
import io, urllib.request
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE
F = Path("forex/ricerca/dati/revisione/bce.parquet")
def bce():
    if not F.exists():
        v = sorted({x for c in TUTTE for x in (c[:3], c[3:])} - {"EUR"}); u = f"https://data-api.ecb.europa.eu/service/data/EXR/D.{'+'.join(v)}.EUR.SP00.A?format=csvdata&startPeriod=2016-01-01&endPeriod=2024-12-31"
        b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ricerca-forex"}), timeout=120).read(); e = pd.read_csv(io.BytesIO(b))
        p = e.pivot_table(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); p.index = pd.to_datetime(p.index); p["EUR"] = 1.0; p.to_parquet(F)
    return pd.read_parquet(F)
def una(c):
    p = bce(); rif = (p[c[3:]] / p[c[:3]]).dropna(); m = dati.minuti(c)["c"]; r = []
    for h in ("13:10", "14:10", "15:10"):
        t = pd.DatetimeIndex([pd.Timestamp(f"{g.date()} {h}") for g in rif.index]).tz_localize("Europe/Berlin").tz_convert("UTC").tz_localize(None)
        x = pd.Series(m.reindex(t, method="ffill", tolerance=pd.Timedelta("5min")).to_numpy(), index=rif.index); r.append((x / rif - 1).dropna() * 1e4)
    d = r[1]; return dict(coppia=c, n=len(d), mediana=d.median(), mad_1310=r[0].abs().median(), mad_1410=d.abs().median(), mad_1510=r[2].abs().median(), p99=d.abs().quantile(.99), max=d.abs().max(), quando=str(d.abs().idxmax().date()), oltre_50pb=int((d.abs() > 50).sum()))
if __name__ == "__main__":
    bce()
    with ProcessPoolExecutor(2) as ex: t = pd.DataFrame(ex.map(una, TUTTE))
    print("scarto fra prezzo di vendita e cambio di riferimento, in punti base"); print(t.round(1).to_string(index=False))
