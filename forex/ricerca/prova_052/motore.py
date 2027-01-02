"""Prova 52: segnale dal cambio fissato dalla Cina, operazioni, spese. Letture in AMBIGUITA.md di questa cartella. Ora di Greenwich senza fuso."""
from functools import lru_cache
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_052.scarica_fixing import fixing

GRUPPO = ["AUDUSD", "NZDUSD"]
ALTRE = "AUDCAD AUDCHF AUDJPY EURAUD GBPAUD EURNZD GBPNZD NZDCAD NZDCHF NZDJPY".split()
TUTTE12 = GRUPPO + ALTRE
DOLLARO = {"EURUSD": -1, "GBPUSD": -1, "USDJPY": 1, "USDCHF": 1}
VERSIONI = {"A": ("s", "08:30"), "B": ("v", "08:30"), "C": ("s", "02:20")}
ENTRATA = "01:20"
FUSI = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": "America/New_York", "NORGES": "Europe/Oslo",
        "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
BANCHE = dati.DATI.parent / "banche_centrali.csv"
NY = "America/New_York"


def istante(giorni, ora: str) -> pd.DatetimeIndex:
    h, m = map(int, ora.split(":"))
    return pd.DatetimeIndex(giorni) + pd.Timedelta(hours=h, minutes=m)


def segnali() -> pd.DataFrame:
    """Una riga per giorno di cambio fissato: v, D, s e il segno di A (s) e B (v), zero se sotto la soglia."""
    f = fixing()
    t = pd.DataFrame(index=f.index)
    t["v"] = f / f.shift(1) - 1
    quando = istante(f.index, "01:00")
    logs = []
    for c, segno in DOLLARO.items():
        d = dati.minuti(c, range(2015, 2025))["c"]
        ix = d.index.values
        q = quando.values.astype(ix.dtype)
        i = np.searchsorted(ix, q, "left") - 1
        buono = (i >= 0) & (q - ix[np.maximum(i, 0)] <= np.timedelta64(30, "m"))
        p = pd.Series(np.where(buono, d.to_numpy(float)[np.maximum(i, 0)], np.nan), index=f.index)
        logs.append((segno * np.log(p / p.shift(1))).rename(c))
        del d
    m = pd.concat(logs, axis=1)
    t["D"] = m.mean(axis=1).where(m.notna().sum(axis=1) >= 3)
    v, D = t["v"].to_numpy(), t["D"].to_numpy()
    s = np.full(len(t), np.nan)
    for i in range(len(t)):
        x, y = D[max(0, i - 250):i], v[max(0, i - 250):i]
        ok = ~(np.isnan(x) | np.isnan(y))
        if ok.sum() >= 120 and not np.isnan(D[i]):
            b, a = np.polyfit(x[ok], y[ok], 1)
            s[i] = v[i] - (a + b * D[i])
    t["s"] = s
    for k, n in (("s", "segno_s"), ("v", "segno_v")):
        soglia = t[k].abs().rolling(250, min_periods=60).median().shift(1)
        t[n] = np.where(t[k].abs() > soglia, np.sign(t[k]), 0.0)
    return t[t.index.year >= 2016]


@lru_cache(None)
def eventi_banche() -> np.ndarray:
    b = pd.read_csv(BANCHE)
    out = []
    for banca, g in b.groupby("banca"):
        t = pd.DatetimeIndex(pd.to_datetime(g["data"] + " " + g["ora_locale"])).tz_localize(FUSI[banca]).tz_convert("UTC")
        out.extend(t.tz_localize(None).to_numpy().astype("datetime64[ns]"))
    return np.sort(np.array(out))


def forti(istanti) -> np.ndarray:
    t = pd.DatetimeIndex(istanti)
    u = t.tz_localize("UTC")
    out = np.zeros(len(t), bool)

    def vicino(fuso, ora, minuto, quando=True):
        loc = u.tz_convert(fuso)
        diff = np.abs(np.asarray(loc.hour) * 60 + np.asarray(loc.minute) + np.asarray(loc.second) / 60 - (ora * 60 + minuto))
        return (diff <= 5) & quando

    anno = np.asarray(t.year)
    prima = np.asarray(t < pd.Timestamp("2022-07-01"))
    for o, m in ((8, 30), (10, 0), (14, 0)):
        out |= vicino(NY, o, m)
    out |= vicino("Europe/London", 12, 0)
    out |= vicino("Europe/London", 7, 0, anno >= 2020)
    out |= vicino("Europe/London", 9, 30, anno < 2020)
    out |= vicino("Europe/Berlin", 13, 45, prima)
    out |= vicino("Europe/Berlin", 14, 15, ~prima)
    ev = eventi_banche()
    x = t.to_numpy().astype("datetime64[ns]")
    i = np.searchsorted(ev, x)
    for j in (np.clip(i - 1, 0, len(ev) - 1), np.clip(i, 0, len(ev) - 1)):
        out |= np.abs(x - ev[j]) <= np.timedelta64(5, "m")
    return out


def giorno_ny(t) -> pd.DatetimeIndex:
    return (pd.DatetimeIndex(t).tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()


def verso(coppia: str, segno) -> np.ndarray:
    """Yuan più debole (segno +1): si vende la valuta australiana o neozelandese."""
    return -segno if coppia[:3] in ("AUD", "NZD") else segno


def operazioni(coppia: str, d: pd.DataFrame, t: pd.DataFrame, versione: str, percorso: bool = False):
    chiave, uscita = VERSIONI[versione]
    s = t[t["segno_" + chiave] != 0]
    ix = d.index.values
    o, h, l = (d[k].to_numpy(float) for k in ("o", "h", "l"))
    qe = istante(s.index, ENTRATA).values.astype(ix.dtype)
    qu = istante(s.index, uscita).values.astype(ix.dtype)
    i = np.searchsorted(ix, qe, "left")
    j = np.searchsorted(ix, qu, "left")
    ok = (i < len(ix)) & (j < len(ix))
    ok[ok] &= ix[i[ok]] - qe[ok] <= np.timedelta64(5, "m")
    ok &= j > i
    saltate = s.index[~ok]
    s, i, j = s[ok], i[ok], j[ok]
    e = pd.DataFrame({"giorno": s.index, "entrata_utc": pd.DatetimeIndex(ix[i]), "uscita_utc": pd.DatetimeIndex(ix[j]), "coppia": coppia,
                      "lato": verso(coppia, s["segno_" + chiave].to_numpy()).astype(int)})
    e["lordo"] = e["lato"] * (o[j] / o[i] - 1)
    compra = pd.DatetimeIndex(np.where(e["lato"] > 0, e["entrata_utc"], e["uscita_utc"]))
    e["differenza"] = spese.differenza(coppia, compra, forti(compra))
    e["scarto"] = spese.scarto(coppia) * (np.where(forti(e["entrata_utc"]), 3, 1) + np.where(forti(e["uscita_utc"]), 3, 1))
    notte = np.zeros(len(e))
    de, du = giorno_ny(e["entrata_utc"]), giorno_ny(e["uscita_utc"])
    for k in np.flatnonzero(du > de):
        giorni = pd.date_range(de[k], du[k] - pd.Timedelta(days=1))
        giorni = giorni[giorni.dayofweek < 5]
        if len(giorni):
            notte[k] = spese.notte(coppia, giorni, int(e["lato"].iloc[k])).sum()
    e["notte"] = notte
    e["netto"] = e["lordo"] - e["differenza"] - e["scarto"] + e["notte"]
    if not percorso:
        return e, saltate
    pezzi = []
    for k in range(len(e)):
        a, b, lato = i[k], j[k], e["lato"].iloc[k]
        avverso = l[a:b] if lato > 0 else h[a:b]
        val = lato * (avverso / o[a] - 1) - e["differenza"].iloc[k] - e["scarto"].iloc[k]
        pezzi.append(pd.DataFrame({"giorno": e["giorno"].iloc[k], "t": ix[a:b], coppia: val}))
    return e, saltate, pd.concat(pezzi, ignore_index=True)


def serie(ops: pd.DataFrame, quota: float, colonna: str = "netto") -> pd.Series:
    """Somma per giorno di calendario(): un'operazione di un giorno fuori calendario va al giorno dopo."""
    cal = dati.calendario()
    k = np.searchsorted(cal.values, pd.DatetimeIndex(ops["giorno"]).values.astype(cal.values.dtype))
    x = np.zeros(len(cal))
    np.add.at(x, k, quota * ops[colonna].to_numpy(float))
    return pd.Series(x, index=cal)
