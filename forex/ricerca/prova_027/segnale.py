"""I tre punteggi, i posti e i pesi. Ogni funzione usa solo dati fino al giorno del segnale."""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import spese

DATI = Path(__file__).parents[1] / "dati" / "p027"
G10 = "USD EUR GBP JPY CHF CAD AUD NZD SEK NOK".split()
SEDICI = G10 + "PLN HUF CZK ZAR MXN SGD".split()
DICIASSETTE = SEDICI + ["TRY"]
TRIMESTRALI = {"AUD", "NZD"}
PAESI = dict(US="USD", GB="GBP", JP="JPY", CH="CHF", AU="AUD", NZ="NZD", CA="CAD", SE="SEK", NO="NOK", DK="DKK", PL="PLN", HU="HUF",
             CZ="CZK", MX="MXN", ZA="ZAR", TR="TRY", HK="HKD", XM="EUR", SG="SGD")
STILI = ("forza", "valore", "interessi")


def cambi() -> pd.DataFrame:
    """Dollari per unità di valuta, dai cambi europei (contro euro)."""
    e = pd.read_csv(DATI / "bce.csv", index_col=0, parse_dates=True).loc[:"2024-12-31"]
    e["EUR"] = 1.0
    e = e[DICIASSETTE]
    return e.rdiv(1.0).mul(e["USD"], axis=0)


def prezzi() -> pd.DataFrame:
    d = pd.read_csv(DATI / "bis_prezzi.csv.gz")
    d = d[d.UNIT_MEASURE.str.startswith("628") & d.FREQ.str.startswith("M")]
    d = d.assign(v=d.REF_AREA.str[:2].map(PAESI))
    t = d.pivot_table(index="TIME_PERIOD", columns="v", values="OBS_VALUE")
    t.index = pd.PeriodIndex(t.index, freq="M")
    return t[DICIASSETTE]


def tassi() -> pd.DataFrame:
    """Tassi in frazione, noti il giorno prima, dal 1999; dal 28/12/2015 sono quelli di spese.tassi()."""
    d = pd.read_csv(DATI / "bis_tassi.csv.gz", dtype=str)
    d = d[d.FREQ.str.startswith("D")]
    d = d.assign(v=d.REF_AREA.str[:2].map(PAESI), x=pd.to_numeric(d.OBS_VALUE, errors="coerce")).dropna(subset=["v", "x"])
    t = d.pivot_table(index="TIME_PERIOD", columns="v", values="x")
    t.index = pd.to_datetime(t.index)
    giorni = pd.date_range("1999-01-01", "2024-12-31")
    yen = t["JPY"].dropna()
    t = t.reindex(giorni)
    t["EUR"] = pd.read_csv(DATI / "bce_depositi.csv", parse_dates=["TIME_PERIOD"]).set_index("TIME_PERIOD")["OBS_VALUE"].reindex(giorni)
    buco1 = (giorni >= "2001-04-01") & (giorni < "2006-03-01") & ~giorni.isin(yen.index)
    buco2 = (giorni >= "2013-05-01") & (giorni < "2016-02-16") & ~giorni.isin(yen.index)
    t.loc[buco1, "JPY"] = 0.0
    t.loc[buco2, "JPY"] = 0.05
    t = t.ffill()
    t["SGD"] = (t["USD"] - 0.75).clip(lower=0.1)
    t = t.reindex(columns=DICIASSETTE).shift(1) / 100
    nuovi = spese.tassi()
    nuovi = nuovi[(nuovi.index >= "2015-12-28") & (nuovi.index <= "2024-12-31")][DICIASSETTE]
    return pd.concat([t[t.index < nuovi.index[0]], nuovi])


def giorni_segnale(cambio: pd.DataFrame, da: str, a: str) -> list:
    """L'ultima data di ogni mese nei cambi europei."""
    u = cambio.index.to_series().groupby(cambio.index.to_period("M")).max()
    return [d for d in u if pd.Timestamp(da) <= d <= pd.Timestamp(a)]


def punteggi(g: pd.Timestamp, valute: list, cambio, cpi, tasso) -> pd.DataFrame:
    """Righe = valute, colonne = forza, valore, interessi; il dollaro vale 0."""
    c = cambio.loc[:g, valute]
    i = tasso.loc[:g, valute]
    m = g.to_period("M")
    fine = c.groupby(c.index.to_period("M")).tail(1)
    fine.index = fine.index.to_period("M")
    date_fine = c.index.to_series().groupby(c.index.to_period("M")).max()
    forza = pd.Series(1.0, index=valute)
    for n in range(11, 0, -1):
        k = m - n
        r = fine.loc[k] / fine.loc[k - 1] - 1
        t = i.loc[date_fine.loc[k - 1]]
        forza = forza * (1 + r + (t - t["USD"]) / 12)
    forza = forza - 1
    vecchio = c[(c.index > g - pd.DateOffset(months=66)) & (c.index <= g - pd.DateOffset(months=54))].mean()
    infl = pd.Series(index=valute, dtype=float)
    for v in valute:
        p = m - 4
        if v in TRIMESTRALI:
            while p.month % 3:
                p = p - 1
        infl[v] = np.log(cpi.at[p, v] / cpi.at[p - 60, v])
    valore = np.log(vecchio / c.iloc[-1]) - (infl - infl["USD"])
    oggi = i.loc[g]
    out = pd.DataFrame({"forza": forza, "valore": valore, "interessi": oggi - oggi["USD"]})
    out.loc["USD"] = 0.0
    if out.isna().any().any():
        raise ValueError(f"punteggio mancante il {g.date()}")
    return out.round(12)


def pesi_stile(x: pd.Series) -> pd.Series:
    w = x.rank(method="average")
    w = w - w.mean()
    su = w[w > 0].sum()
    return w / su if su > 0 else w * 0


def pesi(p: pd.DataFrame, stili) -> pd.Series:
    """Pesi delle valute diverse dal dollaro: media degli stili, senza il dollaro, somma dei valori assoluti 3."""
    w = sum(pesi_stile(p[s]) for s in stili) / len(stili)
    w = w.drop("USD")
    tot = w.abs().sum()
    return w * 3 / tot if tot > 1e-12 else w * 0


def lati_coppie(p: pd.DataFrame, coppie: list) -> pd.Series:
    """Coppia da sola: posti fra le 17, media dei tre; +1 comprata, -1 venduta, 0 pari."""
    media = (sum(p[s].rank(method="average") for s in STILI) / 3).round(9)
    return pd.Series({c: float(np.sign(media[c[:3]] - media[c[3:]])) for c in coppie})
