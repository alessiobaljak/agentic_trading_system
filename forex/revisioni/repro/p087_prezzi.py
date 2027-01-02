"""Revisione prova 87, ricetta 1. Prezzi alle 8:05 di Londra e alle 17:00 di New York rifatti dai minuti grezzi, senza usare prezzi.py.
   python3 -m forex.revisioni.repro.p087_prezzi      (scrive in ricerca/dati/p087/revisione/, taglio al 31 dicembre 2024)"""
from pathlib import Path
import numpy as np, pandas as pd
RADICE = Path(__file__).resolve().parents[2] / "ricerca" / "dati"; FUORI = RADICE / "p087" / "revisione"
COPPIE = "EURUSD GBPUSD USDSEK USDNOK EURAUD EURCAD EURJPY EURNZD AUDUSD NZDUSD USDCAD USDJPY".split()
TAGLIO = pd.Timestamp("2025-01-01")


def minuti(c):
    f = [RADICE / "minuti" / f"{c}_{a}.parquet" for a in range(2013, 2025)]; f = [x for x in f if x.exists()] or sorted((RADICE / "minuti").glob(f"{c}_20[12]*.parquet"))
    r = RADICE / "riempiti" / f"{c}_2023.parquet"; t = [pd.read_parquet(x) for x in f] + ([pd.read_parquet(r)] if r.exists() else [])
    t = pd.concat([x[x.index < TAGLIO] for x in t]); t = t[~t.index.duplicated()].sort_index()
    return t


def uno(c):
    t = minuti(c); u = t.index.tz_localize("UTC"); L = u.tz_convert("Europe/London"); N = u.tz_convert("America/New_York")
    # prezzi isolati sbagliati: stacco oltre il 2% dalla mediana di 11 minuti
    m = t["c"].rolling(11, center=True, min_periods=3).median(); buono = (((t[["o", "h", "l", "c"]].div(m, axis=0)) - 1).abs().max(axis=1) < .02) | m.isna()
    s = N.dayofweek * 1440 + N.hour * 60 + N.minute; aperto = (s < 4 * 1440 + 1020) | (s >= 6 * 1440 + 1020); ok = np.asarray(buono) & np.asarray(aperto)
    t, L, N = t[ok], L[ok], N[ok]; k = np.asarray(L.hour * 60 + L.minute); g = L.tz_localize(None).normalize()
    out = {}
    for nome, a, b in (("p805", 485, 490), ("dopo", 485, 1440), ("p1605", 965, 970)):
        q = (k >= a) & (k < b); out[nome] = pd.Series(t["o"].to_numpy()[q], index=g[q]).groupby(level=0).first()
    gs = (N.tz_localize(None) + pd.Timedelta(hours=7)).normalize(); z = pd.Series(t["c"].to_numpy(), index=gs).groupby(level=0); ch = z.last()[z.size() >= 60]; out["chiude"] = ch
    d = pd.DataFrame(out); d = d[d.index.dayofweek < 5]; d.to_parquet(FUORI / f"{c}.parquet"); return d


if __name__ == "__main__":
    from multiprocessing import Pool
    FUORI.mkdir(parents=True, exist_ok=True)
    with Pool(2) as p:
        for c, d in zip(COPPIE, p.imap(uno, COPPIE)):
            v = RADICE / "p087" / "prezzi_2024"; o = pd.read_parquet(v / f"{c}_ore.parquet"); h = pd.read_parquet(v / f"{c}_chiusure.parquet")["c"]
            a = d["p805"].dropna(); b = o["8"].dropna(); com = a.index.intersection(b.index); x = d["chiude"].dropna(); cm = x.index.intersection(h.index)
            print(c, d.index[0].date(), d.index[-1].date(), "8:05 diversi", int((a[com] != b[com]).sum()), "solo in uno", len(a.index.symmetric_difference(b.index)), "| chiusure diverse", int((x[cm] != h[cm]).sum()), "solo in uno", len(x.index.symmetric_difference(h.index)), flush=True)
