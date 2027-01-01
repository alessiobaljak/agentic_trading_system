"""Prova 003: gambe a ore fisse. python3 -m forex.ricerca.prova_003.calcolo"""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import PRINCIPALI

QUI = Path(__file__).parent
FF, LON, NY, TK = "Europe/Berlin", "Europe/London", "America/New_York", "Asia/Tokyo"
BCE = pd.to_datetime("""2022-07-21 2022-09-08 2022-10-27 2022-12-15 2023-02-02 2023-03-16 2023-05-04 2023-06-15 2023-07-27 2023-09-14
2023-10-26 2023-12-14 2024-01-25 2024-03-07 2024-04-11 2024-06-06 2024-07-18 2024-09-12 2024-10-17 2024-12-12""".split())
# gamba: nome, (ora, città) entrata, (ora, città) uscita, lato per le coppie col dollaro in coda
MATTINA = ("mattina", ("08:00", FF), ("14:15", FF), -1)
SERA = ("pomeriggio", ("16:00", LON), ("16:55", NY), 1)
TK1 = ("tokyo_prima", ("07:00", TK), ("09:55", TK), -1)
TK2 = ("tokyo_dopo", ("09:55", TK), ("07:55", FF), 1)
VERSIONI = {"A": (["EURUSD", "GBPUSD"], [MATTINA, SERA], 1.5), "B": (PRINCIPALI, [MATTINA, SERA], 3 / 7),
            "C": (["EURUSD", "GBPUSD"], [TK1, TK2, MATTINA, SERA], 1.5)}


def utc(giorni, ora, citta):
    t = pd.DatetimeIndex(giorni) + pd.Timedelta(ora + ":00")
    return t.tz_localize(citta).tz_convert("UTC").tz_localize(None)


def gamba(m, coppia, g):
    nome, e, u, lato = g
    if not coppia.endswith("USD"): lato = -lato
    cal = dati.calendario(); te, tu, tf = utc(cal, *e), utc(cal, *u), utc(cal, "16:59", NY)
    idx, o, c = m.index, m["o"].to_numpy(float), m["c"].to_numpy(float); n = len(idx)
    i = np.minimum(idx.searchsorted(te), n - 1); ok = (idx[i] >= te) & (idx[i] <= te + pd.Timedelta("5min"))
    j = idx.searchsorted(tu); jj = np.minimum(j, n - 1); dopo = (j < n) & (idx[jj] <= tf)
    k = np.maximum(idx.searchsorted(tu) - 1, i)                       # ultimo minuto prima dell'uscita, mai prima dell'entrata
    stesso = (~dopo) & (k == i)
    pu = np.where(dopo, o[jj], np.where(stesso, o[i], c[k])); ux = np.where(dopo, idx[jj].to_numpy(), idx[k].to_numpy())
    d = pd.DataFrame({"giorno": cal, "coppia": coppia, "gamba": nome, "lato": lato, "entrata": idx[i], "uscita": ux,
                      "p0": o[i], "p1": pu, "ritardata": dopo & (idx[jj] > tu + pd.Timedelta("5min")), "anticipata": ~dopo})[ok].copy()
    # un'uscita al primo prezzo dopo l'ora ma oltre 5 minuti è "ritardata"; senza prezzi entro le 16:59 è "anticipata"
    r = d.p1 / d.p0 - 1 if coppia.endswith("USD") else 1 - d.p0 / d.p1
    d["lordo"] = d.lato * r
    m_e = np.ones(len(d)); m_u = np.ones(len(d))
    if e == ("14:15", FF): m_e = np.where(d.giorno.isin(BCE), 3, 1)
    if u == ("14:15", FF): m_u = np.where(d.giorno.isin(BCE), 3, 1)
    d["differenza"] = (spese.differenza(coppia, d.entrata) * m_e + spese.differenza(coppia, d.uscita) * m_u) / 2
    d["scarto"] = spese.scarto(coppia) * (m_e + m_u)
    # interessi: entrata e uscita nello stesso giorno di scambio (17:00-17:00 di New York)
    sg = lambda x: (pd.DatetimeIndex(x).tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    assert (sg(d.entrata) == d.giorno.values).all() and (sg(d.uscita) == d.giorno.values).all(), (coppia, nome)
    return d


def operazioni(versione):
    coppie, gambe, quota = VERSIONI[versione]; out = []
    for c in coppie:
        m = dati.minuti(c)
        out += [gamba(m, c, g) for g in gambe]
    d = pd.concat(out).sort_values(["entrata", "coppia"]).reset_index(drop=True); d["quota"] = quota
    d["netto"] = d.lordo - d.differenza - d.scarto
    return d


def serie(d, colonna="netto", extra=None):
    v = d[colonna] if extra is None else d[colonna] - extra
    return (v * d.quota).groupby(d.giorno).sum().reindex(dati.calendario(), fill_value=0.0)
