"""Revisione 028/029: tutte le operazioni rifatte dai file dei prezzi con un programma mio (non importa i motori delle prove), contro i loro file."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
from pathlib import Path
import numpy as np, pandas as pd
from forex.ricerca import spese
R = Path("/home/user/agentic_trading_system/forex/ricerca"); T = R / "dati/revisione_028"
COPPIE = "EURUSD GBPUSD AUDUSD NZDUSD USDJPY USDCHF USDCAD USDSEK USDNOK".split()
NY = "America/New_York"
mio = pd.DatetimeIndex(pd.read_csv(T / "calendario_mio.csv").iloc[:, 0]); mio = mio[mio != pd.Timestamp("2003-09-15")]
def feriale_prima(d):
    d -= pd.Timedelta(days=1)
    while d.dayofweek > 4 or (d.month, d.day) in ((12, 25), (1, 1)): d -= pd.Timedelta(days=1)
    return d
def utc(d, h, m=0): return pd.Timestamp(d.year, d.month, d.day, h, m, tz=NY).tz_convert("UTC").tz_localize(None)
def scambio(t):
    n = t.tz_localize("UTC").tz_convert(NY); d = pd.Timestamp(n.date()) + pd.Timedelta(days=1 if n.hour >= 17 else 0)
    while d.dayofweek > 4: d += pd.Timedelta(days=1)
    return d
def tassi():
    f = [pd.read_csv(x, index_col=0, parse_dates=True) for x in (R / "dati/p029/tassi_2000_2012.csv", R / "dati/p028/tassi_2013_2015.csv", R / "tassi.csv")]
    d = pd.concat([f[0], f[1][f[1].index >= "2013-01-01"], f[2][f[2].index >= "2016-01-01"]])
    return d.reindex(pd.date_range(d.index[0], "2024-12-31")).ffill()
TS = tassi()
def grezzi(c):
    d = pd.concat([pd.read_parquet(f) for f in sorted((R / "dati/minuti").glob(f"{c}_20*.parquet")) if 2000 <= int(f.stem[-4:]) <= 2024]).sort_index()
    return d[~d.index.duplicated()]
def esegui(c, d, giorni, h_in=(16, 0), h_out=(16, 0)):
    """d = prezzi grezzi; una riga per giorno: prezzi del primo minuto da h_in e da h_out, in ora di New York."""
    ix = d.index; o = d["o"].to_numpy(float); cl = d["c"].to_numpy(float); w = ix.tz_localize("UTC").tz_convert(NY)
    aperto = ~((w.dayofweek == 5) | ((w.dayofweek == 4) & (w.hour >= 17)) | ((w.dayofweek == 6) & (w.hour < 17)))
    ix, o, cl = ix[aperto], o[aperto], cl[aperto]
    gs = (w[aperto].tz_localize(None) + pd.Timedelta(hours=7)).normalize(); q = pd.Series(cl).groupby(np.asarray(gs)).agg(["last", "size"]); q = q[(q["size"] >= 60) & (q.index.dayofweek < 5)]["last"]
    out = []; lato = 1 if c.endswith("USD") else -1
    for du in giorni:
        de = feriale_prima(du); i = ix.searchsorted(utc(de, *h_in)); 
        if i >= len(ix) or ix[i] - utc(de, *h_in) > pd.Timedelta(minutes=5): continue
        j = ix.searchsorted(utc(du, *h_out)); p1, p2 = o[i], o[j]
        conv = 1.0 if lato == 1 else q[q.index < de].iloc[-1] / q[q.index < du].iloc[-1] if (q.index < de).any() else 1.0
        n = 0.0; g = scambio(ix[i]); f = scambio(ix[j]); nn = 0
        mer = 3 if c == "USDCAD" else 2
        while g < f:
            if g.dayofweek < 5:
                r = TS.loc[g - pd.Timedelta(days=1)] / 100; est = c[:3] if lato == 1 else c[3:]
                n += (r[est] - r["USD"] - 0.0075) / 360 * (3 if g.dayofweek == mer else 1)
            g += pd.Timedelta(days=1); nn += 1
        out.append(dict(coppia=c, data=du, de=de, t1=ix[i], t2=ix[j], lato=lato, lordo=lato * (p2 / p1 - 1) * conv, esatto=(p2 / p1 - 1) if lato == 1 else (p1 / p2 - 1), notte=n, notti=nn, conv=conv, rap=p2 / p1))
    return pd.DataFrame(out)
def principale():
    tutte = []
    for c in COPPIE:
        d = grezzi(c); tutte.append(esegui(c, d, mio)); print(c, len(tutte[-1]), flush=True)
    x = pd.concat(tutte); x.to_parquet(T / "mie_operazioni.parquet")
    for nome, f, da, al in (("028 A 2016-24", "prova_028/operazioni_A.csv.gz", 2016, 2024), ("028 A 2013-15", "prova_028/operazioni_A_2013_2015.csv.gz", 2013, 2015), ("029 A 2000-12", "prova_029/operazioni_A.csv.gz", 2000, 2012)):
        s = pd.read_csv(R / f, parse_dates=["entrata", "uscita"]); m = x[x.data.dt.year.between(da, al)]
        k = s.merge(m, left_on=["coppia", "entrata"], right_on=["coppia", "t1"], how="outer", suffixes=("", "_m"), indicator=True)
        b = k[k._merge == "both"]; dl, dn = (b.lordo - b.lordo_m).abs(), (b.notte - b.notte_m).abs()
        print(f"{nome}: loro {len(s)} mie {len(m)} in comune {len(b)}; uscite diverse {(b.uscita != b.t2).sum()}; lordo: scarto massimo {dl.max():.2e}, oltre 1e-6 {(dl > 1e-6).sum()}; notte massimo {dn.max():.2e}, oltre 1e-7 {(dn > 1e-7).sum()}")
        for r in k[k._merge != "both"].head(12).itertuples(): print("   ", r._merge, r.coppia, r.entrata, r.t1)
        for r in b[(dl > 1e-6) | (dn > 1e-7) | (b.uscita != b.t2)].head(12).itertuples(): print("    diversa", r.coppia, r.entrata, r.uscita, r.t2, f"{r.lordo:.6f} {r.lordo_m:.6f} notte {r.notte:.7f} {r.notte_m:.7f}")
        a = (m.lordo * 1).sum() / 3; e = m.esatto.sum() / 3; print(f"    lordo sommato a un terzo: loro {(s.lordo * s.peso).sum():.4f} mie {a:.4f}; con il cambio dell'uscita {e:.4f}")
if __name__ == "__main__": principale()
