"""Prova 029: operazioni, spese e serie. Nessun risultato in questo file."""
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

QUI = Path(__file__).parent
PASSAGGIO = Path("forex/ricerca/dati/p029")
NY, LON, FRA = "America/New_York", "Europe/London", "Europe/Berlin"
GRUPPO = "EURUSD GBPUSD USDJPY USDCHF USDCAD AUDUSD NZDUSD USDSEK USDNOK".split()
ANNI = range(2000, 2013)
MISURE = (2, 3, 6)          # volte la misura di differenza e scarto: della prova, triple, triple di quelle raddoppiate


def valuta(c):
    return c[:3] if c[3:] == "USD" else c[3:]


def lato_di(c):             # si vendono dollari
    return 1 if c[3:] == "USD" else -1


def calendario():
    g = pd.bdate_range("2000-01-03", "2012-12-31")
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


@lru_cache(None)
def riunioni():
    return pd.read_csv(QUI / "calendario.csv")


def ora_ny(d, h, m):
    return (d + pd.Timedelta(hours=h, minutes=m)).tz_localize(NY).tz_convert("UTC").tz_localize(None)


@lru_cache(None)
def annunci():
    return {pd.Timestamp(r.data): ora_ny(pd.Timestamp(r.data), *map(int, r.ora_ny.split(":"))) for r in riunioni().itertuples()}


def data_di_scambio(t):
    d = (t.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    return d + pd.Timedelta(days=7 - d.dayofweek) if d.dayofweek >= 5 else d


@lru_cache(None)
def minuti(c):
    anni = [a for a in ANNI if Path(f"forex/ricerca/dati/minuti/{c}_{a}.parquet").exists()]
    return dati.minuti(c, anni)


@lru_cache(None)
def dollari(c):
    """Dollari per unità della seconda valuta, chiusura di ogni giorno di scambio (None se è il dollaro)."""
    if c[3:] == "USD":
        return None
    d = minuti(c)
    g = (d.index.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    x = d.groupby(g)["c"].last()[d.groupby(g).size() >= 60]
    return 1 / x[x.index.dayofweek < 5]


def cambio(s, d):
    if s is None:
        return 1.0
    i = s.index.searchsorted(d) - 1          # ultima chiusura di un giorno precedente
    return float(s.iat[max(i, 0)])


@lru_cache(None)
def tassi():
    """Tasso di ogni valuta in frazione l'anno, noto il giorno prima."""
    d = pd.read_csv(PASSAGGIO / "tassi_2000_2012.csv", index_col=0, parse_dates=True)
    d = d.reindex(pd.date_range(d.index[0], d.index[-1] + pd.Timedelta(days=1))).ffill()
    return d.shift(1).bfill() / 100


def notte(c, giorni, lato):
    """Stessa formula di spese.notte, sui tassi di questi anni."""
    if not len(giorni):
        return 0.0
    g = pd.DatetimeIndex(giorni)
    t = tassi().loc[g]
    m = max(spese.MARGINE.get(c[:3], spese.MARGINE_BASE), spese.MARGINE.get(c[3:], spese.MARGINE_BASE))
    notti = np.where(g.dayofweek == (3 if c in spese.GIOVEDI else 2), 3, 1) * (g.dayofweek < 5)
    return float(((lato * (t[c[:3]] - t[c[3:]]).to_numpy() - m) / 360 * notti).sum())


@lru_cache(None)
def misura(c):
    """Media 2016-2024 di spese.differenza alle 16:00 di New York."""
    t = (dati.calendario() + pd.Timedelta(hours=16)).tz_localize(NY)
    return float(spese.differenza(c, t).mean())


@lru_cache(None)
def per_tre(t):
    """3 se l'ordine cade a 5 minuti o meno da un annuncio del calendario o da un'ora fissa di forex/README.md."""
    if any(abs((t - a).total_seconds()) <= 300 for a in annunci().values()):
        return 3
    u = t.tz_localize("UTC")
    n, l, f = u.tz_convert(NY), u.tz_convert(LON), u.tz_convert(FRA)
    ore = [(n, 8, 30), (n, 10, 0), (n, 14, 0), (l, 12, 0), (l, 9, 30), (f, 13, 45)]
    return 3 if any(abs(z.hour * 60 + z.minute - h * 60 - m) <= 5 for z, h, m in ore) else 1


def costi(c, t, volte):
    """Differenza (se è l'ordine di chi compra) e scarto di un ordine all'ora t."""
    n = t.tz_localize("UTC").tz_convert(NY)
    chiusura = spese.CHIUSURA[0] if (n.hour == 16 and n.minute >= 55) else 0.0          # tutte le nove sono coppie principali o scandinave
    if chiusura and c[3:] in ("SEK", "NOK"):
        chiusura = spese.CHIUSURA[1]
    q = per_tre(t)
    return volte * (misura(c) * q + chiusura), volte * spese.scarto(c) * q


def operazione(c, de, du, percorso=False):
    """Una coppia, entrata alle 16:00 di New York di de, uscita alle 16:00 di du. None se manca il prezzo dell'entrata."""
    m = minuti(c)
    idx = m.index
    te, tx = ora_ny(de, 16, 0), ora_ny(du, 16, 0)
    i = idx.searchsorted(te)
    if i >= len(idx) or idx[i] > te + pd.Timedelta(minutes=5):
        return None
    j = idx.searchsorted(tx)
    t1, t2 = idx[i], idx[j]
    p1, p2, lato = float(m["o"].iat[i]), float(m["o"].iat[j]), lato_di(c)
    cm = cambio(dollari(c), du) / cambio(dollari(c), de)
    notti = pd.date_range(data_di_scambio(t1), data_di_scambio(t2), inclusive="left")
    n = notte(c, notti, lato)
    uno = notte(c, pd.DatetimeIndex([data_di_scambio(t1)]), lato) if data_di_scambio(t2) > data_di_scambio(t1) else 0.0
    t17 = ora_ny(de, 17, 0)
    segno17 = float(m["c"].iat[max(idx.searchsorted(t17) - 1, i)])
    lordo = lato * (p2 / p1 - 1) * cm
    r = dict(data=du, coppia=c, lato=lato, entrata=t1, uscita=t2, giorno_entrata=data_di_scambio(t1), giorno_uscita=data_di_scambio(t2),
             lordo=lordo, notte=n, notti=len(notti), ritardo=(t2 - tx).total_seconds() / 60)
    a = annunci().get(du)
    if a is not None:
        pa = float(m["o"].iat[idx.searchsorted(a)])
        r["lordo_prima"] = lato * (pa / p1 - 1) * cm
        r["lordo_dopo"] = lordo - r["lordo_prima"]
    for v in MISURE:
        (d1, s1), (d2, s2) = costi(c, t1, v), costi(c, t2, v)
        if lato == 1:
            entrata, esce = p1 * (1 + d1) * (1 + s1), p2 * (1 - s2)
            senza = lato * (p2 * (1 + 0) / (p1 * (1 + d1)) - 1) * cm
        else:
            entrata, esce = p1 * (1 - s1), p2 * (1 + d2) * (1 + s2)
            senza = lato * (p2 * (1 + d2) / p1 - 1) * cm
        prezzi = lato * (esce / entrata - 1) * cm
        r[f"netto{v}"] = prezzi + n
        r[f"g1_{v}"] = lato * (segno17 / entrata - 1) * cm + uno
        r[f"differenza{v}"] = lordo - senza
        r[f"scarto{v}"] = senza - prezzi
        if percorso and v == 2:
            x = m["c"].iloc[i:j]
            y = lato * (x / entrata - 1) * cm
            y[y.index >= t17] += uno
            y.index = y.index + pd.Timedelta(minutes=1)
            r["percorso"] = pd.concat([y, pd.Series([prezzi + n], index=[t2 + pd.Timedelta(minutes=1)])])
            r["t17"] = t17
    return r


def serie(righe, v=2):
    """Guadagno del conto giorno per giorno da righe pesate (colonna peso)."""
    x = pd.Series(0.0, index=calendario())
    if not len(righe):
        return x
    p = righe.assign(a=righe.peso * righe[f"netto{v}"], b=righe.peso * righe[f"g1_{v}"])
    g = p.groupby("data").agg(a=("a", "sum"), b=("b", "sum"), de=("giorno_entrata", "min"), du=("giorno_uscita", "max"))
    for r in g.itertuples():
        x[r.de] += r.b
        x[r.du] += (r.a - r.b) / (1 + r.b)
    return x


def dentro_il_giorno(righe):
    """Perdita peggiore dentro un giorno di scambio (dalle 17:00), minuto per minuto."""
    peggio = (0.0, None)
    for d, g in righe.groupby("data"):
        p = pd.concat([r.percorso * r.peso for r in g.itertuples()], axis=1).sort_index().ffill().fillna(0).sum(axis=1)
        t17 = g.t17.iloc[0]
        prima, dopo = p[p.index <= t17], p[p.index > t17]
        base = float(prima.iloc[-1]) if len(prima) else 0.0
        for quale, v in (("entrata", prima.min()), ("uscita", (dopo.min() - base) / (1 + base))):
            if v < peggio[0]:
                peggio = (float(v), f"{d.date()} ({quale})")
    return peggio
