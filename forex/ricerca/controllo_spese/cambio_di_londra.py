"""Quanto si allarga la differenza fra acquisto e vendita attorno alle 16:00 di Londra, rispetto alla media dell'ora che usa la nostra tabella. Solo differenze: nessun guadagno viene calcolato.
Fonti: FXCM tutto il 2023 (25 coppie, seconda_fonte.py scarica) e Dukascopy, scambi veri, i mesi già scaricati da dukascopy.py.
Uso: PYTHONPATH=. python3 forex/ricerca/controllo_spese/cambio_di_londra.py"""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.seconda_fonte import DIRETTE, fxcm

T = Path("forex/ricerca/dati/seconda/tmp"); MINUTI = [("15:30", 930), ("15:55", 955), ("15:59", 959), ("16:00", 960), ("16:01", 961), ("16:02", 962), ("16:04", 964), ("16:10", 970), ("16:30", 990)]


def righe(s: pd.Series, c: str, fonte: str):
    """s = differenza in frazione del prezzo, un numero al minuto (Greenwich)."""
    lo, ny = (s.index.tz_localize("UTC").tz_convert(z) for z in ("Europe/London", "America/New_York")); d = pd.DataFrame({"s": s.to_numpy(), "g": lo.normalize().tz_localize(None), "m": lo.hour * 60 + lo.minute, "h": ny.hour, "w": lo.dayofweek}); d = d[d.w < 5]
    ora = d[(d.m >= 930) & (d.m < 1020)].groupby("g").s.mean(); p = d.pivot_table(index="g", columns="m", values="s"); u = pd.Series(pd.bdate_range("2013-01-01", "2024-12-31")); fine = u.groupby(u.dt.to_period("M")).apply(lambda x: list(x[-3:])).explode(); ultimi = p.index.isin(list(fine))
    out = []
    for nome, m in MINUTI:
        x = p[m].dropna(); i = x.index.tz_localize("Europe/London") + pd.Timedelta(minutes=m); n = spese.differenza(c, i.tz_convert("UTC").tz_localize(None)) - spese.RICARICO; f = pd.Series(ultimi, index=p.index).reindex(x.index).to_numpy()
        out.append((fonte, c, nome, x.mean() * 1e4, x.mean() / ora.reindex(x.index).mean(), x[f].mean() / ora.reindex(x.index)[f].mean() if f.any() else np.nan, x.quantile(.95) * 1e4, n.mean() * 1e4, len(x), int(f.sum())))
    return out


if __name__ == "__main__":
    R = []
    for c in DIRETTE: d = fxcm(c); R += righe(((d.ao - d.o) / d.o).clip(lower=0), c, "fxcm")
    for q in sorted(T.glob("duka_??????_20??-??.parquet")):
        c = q.stem[5:11]; d = pd.read_parquet(q); s = pd.Series(((d.askPrice - d.bidPrice) / d.bidPrice).to_numpy(), index=pd.to_datetime(d.timestamp, unit="ms")); R += righe(s.groupby(s.index.floor("min")).mean(), c, "dukascopy")
    t = pd.DataFrame(R, columns="fonte coppia minuto media_bp rapporto rapporto_ultimi_tre_giorni p95_bp nostra_bp giorni giorni_fine_mese".split()); t.round(3).to_csv(Path(__file__).with_suffix(".csv"), index=False)
    for f, x in t.groupby("fonte"): print(f); print(x.groupby("minuto", sort=False)[["media_bp", "rapporto", "rapporto_ultimi_tre_giorni", "p95_bp", "nostra_bp"]].mean().round(2).to_string())
    print(t[(t.minuto == "16:01")].round(2).to_string(index=False))
