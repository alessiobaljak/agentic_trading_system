"""Prova 028: operazioni, spese e serie. Nessun risultato in questo file."""
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

QUI = Path(__file__).parent
PASSAGGIO = Path("forex/ricerca/dati/p028")
NY, LON, FRA, UTC = "America/New_York", "Europe/London", "Europe/Berlin", "UTC"
GRUPPO = "EURUSD GBPUSD USDJPY USDCHF USDCAD AUDUSD NZDUSD USDSEK USDNOK".split()
COL_DOLLARO = [c for c in TUTTE if "USD" in c]
ZONE = dict(BCE="Europe/Berlin", FED=NY, BOE=LON, BOJ="Asia/Tokyo", RBA="Australia/Sydney", SNB="Europe/Zurich", RIKSBANK="Europe/Stockholm", NORGES="Europe/Oslo")
CANCELLATE = {"2020-03-18"}          # segnata «cancelled» sul sito della banca americana
PRIMA = ("2013-01-30 2013-03-20 2013-05-01 2013-06-19 2013-07-31 2013-09-18 2013-10-30 2013-12-18 2014-01-29 2014-03-19 2014-04-30 2014-06-18 "
         "2014-07-30 2014-09-17 2014-10-29 2014-12-17 2015-01-28 2015-03-18 2015-04-29 2015-06-17 2015-07-29 2015-09-17 2015-10-28 2015-12-16").split()


def valuta(c):
    return c[:3] if c[3:] == "USD" else c[3:]


def lato_di(c):                     # si vendono dollari
    return 1 if c[3:] == "USD" else -1


def calendario(prima=False):
    if not prima:
        return dati.calendario()
    g = pd.bdate_range("2013-01-01", "2015-12-31")
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def decisioni(prima=False):
    if prima:
        return [pd.Timestamp(x) for x in PRIMA]
    d = pd.read_csv("forex/ricerca/banche_centrali.csv")
    d = d[(d.banca == "FED") & ~d.data.isin(CANCELLATE) & (d.data >= "2016-01-01") & (d.data <= "2024-12-31")]
    return [pd.Timestamp(x) for x in sorted(d.data)]


def coppie_di_giorni(giorni_u, prima=False):
    cal = calendario(prima)
    out = []
    for d in giorni_u:
        i = cal.get_loc(d)
        if i > 0:
            out.append((cal[i - 1], d))
    return out


@lru_cache(None)
def annunci():
    d = pd.read_csv("forex/ricerca/banche_centrali.csv")
    t = [pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(ZONE[r.banca]).tz_convert(UTC).tz_localize(None) for r in d.itertuples()]
    return np.sort(np.array(t, dtype="datetime64[ns]"))


@lru_cache(None)
def per_tre(t):
    """3 se l'ordine (ora di Greenwich) cade a 5 minuti o meno da un annuncio o da un'ora fissa di forex/README.md."""
    a, x, cinque = annunci(), np.datetime64(t.value, "ns"), np.timedelta64(5, "m")
    i = np.searchsorted(a, x - cinque)
    if i < len(a) and a[i] <= x + cinque:
        return 3
    u = t.tz_localize(UTC)
    n, l, f = u.tz_convert(NY), u.tz_convert(LON), u.tz_convert(FRA)
    ore = [(n, 8, 30), (n, 10, 0), (n, 14, 0), (l, 12, 0), (l, 7, 0) if l.year >= 2020 else (l, 9, 30),
           (f, 13, 45) if f < pd.Timestamp("2022-07-01", tz=FRA) else (f, 14, 15)]
    return 3 if any(abs(z.hour * 60 + z.minute - h * 60 - m) <= 5 for z, h, m in ore) else 1


@lru_cache(None)
def differenza_media(c, giorno_sett, ora, minuto):
    """Per il 2013-2015: media 2016-2024 allo stesso giorno della settimana e alla stessa ora di New York."""
    t = []
    for a in range(2016, 2025):
        for m in range(1, 13):
            x = pd.Timestamp(a, m, 1)
            x += pd.Timedelta(days=(giorno_sett - x.dayofweek) % 7)
            t.append(x + pd.Timedelta(hours=ora, minutes=minuto))
    return float(spese.differenza(c, pd.DatetimeIndex(t).tz_localize(NY)).mean())


def differenza(c, t, prima):
    if not prima:
        return float(spese.differenza(c, [t])[0])
    n = t.tz_localize(UTC).tz_convert(NY)
    return differenza_media(c, n.dayofweek, n.hour, n.minute)


@lru_cache(None)
def tassi(prima=False):
    if not prima:
        return spese.tassi()
    d = pd.read_csv(PASSAGGIO / "tassi_2013_2015.csv", index_col=0, parse_dates=True)
    return d.shift(1).bfill() / 100


def notte(c, giorni, lato, prima):
    if not len(giorni):
        return np.array([])
    if not prima:
        return spese.notte(c, giorni, lato)
    g = pd.DatetimeIndex(giorni)                               # stessa formula di spese.notte
    t = tassi(True).loc[g]
    m = max(spese.MARGINE.get(c[:3], spese.MARGINE_BASE), spese.MARGINE.get(c[3:], spese.MARGINE_BASE))
    notti = np.where(g.dayofweek == (3 if c in spese.GIOVEDI else 2), 3, 1) * (g.dayofweek < 5)
    return (lato * (t[c[:3]] - t[c[3:]]).to_numpy() - m) / 360 * notti


@lru_cache(2)
def minuti(c, prima=False):
    return dati.minuti(c, [2013, 2014, 2015] if prima else None)


def data_di_scambio(t):
    d = (t.tz_localize(UTC).tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    return d + pd.Timedelta(days=7 - d.dayofweek) if d.dayofweek >= 5 else d


def ora_ny(d, h, m):
    return (d + pd.Timedelta(hours=h, minutes=m)).tz_localize(NY).tz_convert(UTC).tz_localize(None)


@lru_cache(None)
def dollari(c, prima=False):
    """Dollari per unità della seconda valuta, chiusura di ogni giorno di scambio."""
    if c[3:] == "USD":
        return None
    if not prima:
        return dati.in_dollari(c[3:])
    d = minuti(c, True)                                        # qui la seconda valuta ha sempre il dollaro davanti
    g = (d.index.tz_localize(UTC).tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    x = d.groupby(g)["c"].last()[d.groupby(g).size() >= 60]
    return 1 / x[x.index.dayofweek < 5]


def cambio(s, d):
    if s is None:
        return 1.0
    x = s.loc[:d - pd.Timedelta(days=1)]
    return float(x.iloc[-1] if len(x) else s.iloc[0])


def operazione(c, de, du, uscita=(16, 0), prima=False, percorso=False):
    """Una coppia, entrata alle 16:00 di New York di de, uscita da du. None se l'entrata manca."""
    m = minuti(c, prima)
    idx = m.index
    te, tx = ora_ny(de, 16, 0), ora_ny(du, *uscita)
    i = idx.searchsorted(te)
    if i >= len(idx) or idx[i] > te + pd.Timedelta(minutes=5):
        return None
    j = idx.searchsorted(tx)
    t1, t2 = idx[i], idx[j]
    p1, p2, lato, s = float(m["o"].iat[i]), float(m["o"].iat[j]), lato_di(c), spese.scarto(c)
    q1, q2 = per_tre(t1), per_tre(t2)
    compra = t1 if lato == 1 else t2
    d = differenza(c, compra, prima) * (q1 if lato == 1 else q2)
    cm = cambio(dollari(c, prima), du) / cambio(dollari(c, prima), de)

    def prezzi(kd, ks):
        if lato == 1:
            return p1 * (1 + d * kd) * (1 + s * q1 * ks), p2 * (1 - s * q2 * ks)
        return p1 * (1 - s * q1 * ks), p2 * (1 + d * kd) * (1 + s * q2 * ks)

    def frazione(kd, ks):
        a, b = prezzi(kd, ks)
        return lato * (b / a - 1) * cm

    lordo, solo_d, tutto, doppia = frazione(0, 0), frazione(1, 0), frazione(1, 1), frazione(2, 1)
    notti = pd.date_range(data_di_scambio(t1), data_di_scambio(t2), inclusive="left")
    n = notte(c, notti, lato, prima)
    n17 = float(notte(c, pd.DatetimeIndex([data_di_scambio(t1)]), lato, prima)[0]) if data_di_scambio(t2) > data_di_scambio(t1) else 0.0
    t17 = ora_ny(de, 17, 0)
    k = idx.searchsorted(t17)
    entrata = prezzi(1, 1)[0]
    segno17 = float(m["c"].iat[k - 1]) if k > i else p1
    g1 = lato * (segno17 / entrata - 1) * cm + n17
    netto = tutto + float(n.sum())
    r = dict(data=du, coppia=c, lato=lato, entrata=t1, uscita=t2, giorno_entrata=data_di_scambio(t1), giorno_uscita=data_di_scambio(t2),
             lordo=lordo, differenza=lordo - solo_d, scarto=solo_d - tutto, notte=float(n.sum()), notti=len(notti), netto=netto,
             netto_doppia=doppia + float(n.sum()), g1=g1, g1_doppia=lato * (segno17 / prezzi(2, 1)[0] - 1) * cm + n17, per3=(q1, q2),
             ritardo=(t2 - tx).total_seconds() / 60)
    if percorso:
        x = m["c"].iloc[i:j]                                   # minuti prima di quello dell'uscita
        v = lato * (x / entrata - 1) * cm
        v[v.index >= t17] += n17
        v.index = v.index + pd.Timedelta(minutes=1)
        r["percorso"] = pd.concat([v, pd.Series([netto], index=[t2 + pd.Timedelta(minutes=1)])])
        r["t17"] = t17
    return r
