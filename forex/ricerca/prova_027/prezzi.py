"""Dai minuti: prezzo e istante di ogni ordine del mese e chiusure giornaliere. Salvati in dati/p027 (mai nel repository)."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_027.segnale import DATI, DICIASSETTE

SENZA_REGOLA = [c for c in TUTTE if c[:3] not in DICIASSETTE or c[3:] not in DICIASSETTE]
COPPIE = [c for c in TUTTE if c not in SENZA_REGOLA]
FUSI = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": "America/New_York", "NORGES": "Europe/Oslo",
        "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}


def coppia_di(v: str) -> tuple:
    """(coppia contro dollaro, segno): +1 se comprare la valuta è comprare la coppia."""
    return (v + "USD", 1) if v + "USD" in TUTTE else ("USD" + v, -1)


def _riunioni():
    d = pd.read_csv(DATI.parents[1] / "banche_centrali.csv")
    return pd.DatetimeIndex([pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(FUSI[r.banca]).tz_convert("UTC").tz_localize(None) for r in d.itertuples()]).sort_values()


def per_tre(t: pd.Timestamp, riunioni) -> float:
    """3 se l'ordine cade entro 5 minuti da un'ora di notizie del README o da una riunione di banca centrale, altrimenti 1."""
    u = t.tz_localize("UTC")
    ore = [("America/New_York", "08:30"), ("America/New_York", "10:00"), ("America/New_York", "14:00"), ("Europe/London", "12:00"),
           ("Europe/London", "07:00" if t.year >= 2020 else "09:30"),
           ("Europe/Berlin", "13:45" if t < pd.Timestamp("2022-07-01") else "14:15")]
    for fuso, ora in ore:
        x = u.tz_convert(fuso)
        ev = pd.Timestamp(f"{x.date()} {ora}").tz_localize(fuso)
        if abs((x - ev).total_seconds()) <= 300:
            return 3.0
    return 3.0 if (abs((riunioni - t).total_seconds()) <= 300).any() else 1.0


def giorni_ordine(cal: pd.DatetimeIndex) -> list:
    return list(cal.to_series().groupby(cal.to_period("M")).min())


def una(c: str) -> tuple:
    d = dati.minuti(c)
    cal = dati.calendario()
    riunioni = _riunioni()
    idx = d.index
    ordini = []
    for giorno in giorni_ordine(cal) + [None]:
        if giorno is None:                                   # chiusura finale: l'ultimo minuto prima delle 17:00 di New York del 31/12/2024
            fine = pd.Timestamp("2024-12-31 17:00").tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
            k = idx.searchsorted(fine) - 1
            t, p, ritardo, quando = idx[k], float(d["c"].iloc[k]), 0.0, cal[-1]
        else:
            voluto = (giorno + pd.Timedelta(hours=10)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
            k = idx.searchsorted(voluto)
            t, p = idx[k], float(d["o"].iloc[k])
            ritardo = (t - voluto).total_seconds() / 60
            quando = (t.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        mult = per_tre(t, riunioni)
        ordini.append(dict(quando=cal[cal.searchsorted(quando)], istante=t, prezzo=p, ritardo=ritardo, per_tre=mult,
                           diff=float(spese.differenza(c, [t])[0]) * mult, scarto=spese.scarto(c) * mult))
    g = dati.giorni(c)
    chiusura = g[["c", "h", "l"]].reindex(cal)
    mancanti = int(chiusura["c"].isna().sum())
    chiusura["c"] = chiusura["c"].ffill()
    return c, pd.DataFrame(ordini), chiusura, mancanti


def estrai() -> dict:
    f = DATI / "estratti.pkl"
    if f.exists():
        return pd.read_pickle(f)
    with ProcessPoolExecutor(2) as ex:
        out = {c: dict(ordini=o, chiusure=g, mancanti=m) for c, o, g, m in ex.map(una, COPPIE)}
    pd.to_pickle(out, f)
    return out


if __name__ == "__main__":
    e = estrai()
    r = pd.concat([v["ordini"].assign(c=c) for c, v in e.items()])
    print(len(e), "coppie; ordini in ritardo oltre 30 minuti:", int((r.ritardo > 30).sum()), "; per tre:", int((r.per_tre > 1).sum()),
          "; giorni senza prezzo (somma):", sum(v["mancanti"] for v in e.values()))
