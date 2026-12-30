"""Prova 231: caricamento e controlli dei dati. Solo fino al 31/12/2024. Legge solo file gia' scaricati."""
from __future__ import annotations
import re
from pathlib import Path
import numpy as np
import pandas as pd
from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"
MEZZE = ["2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27",
         "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24"]


def yahoo() -> pd.DataFrame:
    d = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    return vault.taglia(d)


def _giornaliero(tipo):
    d = pd.read_csv(DATI / f"alpaca_SPY_1Day_2016-01-01_2024-12-31_{tipo}.csv.gz")
    d.index = pd.to_datetime(d["ora"].str[:10])
    return vault.taglia(d)


def file_minuto():
    fine = {1: "04-01", 4: "07-01", 7: "10-01", 10: "01-01"}
    out = []
    for a in range(2016, 2025):
        for m in (1, 4, 7, 10):
            out.append(DATI / f"alpaca_SPY_1Min_{a}-{m:02d}-01_{a + (m == 10)}-{fine[m]}_all.csv.gz")
    return out


def minuto() -> pd.DataFrame:
    """Una riga per seduta: prezzo noto a un quarto d'ora dalla chiusura (ultima barra iniziata prima), ora della barra, ultimo prezzo di seduta."""
    righe = []
    for f in file_minuto():
        d = pd.read_csv(f, usecols=["ora", "Close"])
        g, hm = d["ora"].str[:10], d["ora"].str[11:16]
        mezza = g.isin(MEZZE)
        apre, taglio, chiude = "09:30", np.where(mezza, "12:45", "15:45"), np.where(mezza, "13:00", "16:00")
        sed = (hm >= apre) & (hm < chiude)
        p = d[sed & (hm < taglio)].groupby(g).agg(p1545=("Close", "last"), ora1545=("ora", "last"))
        p["ultimo"] = d[sed].groupby(g)["Close"].last()
        righe.append(p)
    p = pd.concat(righe)
    p.index = pd.to_datetime(p.index)
    dop = p[p.index.duplicated(keep=False)]          # i file trimestrali includono il primo giorno del trimestre dopo
    assert (dop.groupby(level=0)["p1545"].agg(lambda v: v.max() / v.min() - 1) < 0.02).all()
    p.attrs["doppi"] = int(p.index.duplicated().sum())
    p = p[~p.index.duplicated(keep="last")]
    return vault.taglia(p.sort_index())


def carica():
    y = yahoo()
    m = minuto()
    grezze, tutte = _giornaliero("raw"), _giornaliero("all")
    fattore = (grezze["Close"] / tutte["Close"]).reindex(m.index)          # fattore di rettifica del giorno (noto dal mattino)
    m["p1545_grezzo"] = m["p1545"] * fattore
    m["ultimo_grezzo"] = m["ultimo"] * fattore
    return y, m, grezze


def controlli():
    y, m, grezze = carica()
    out, errori = {}, []
    s = y.loc["2016":]
    out["sedute_yahoo_2016_2024"] = len(s)
    out["sedute_minuto"] = len(m)
    out["solo_yahoo"] = [str(x.date()) for x in s.index.difference(m.index)]
    out["solo_minuto"] = [str(x.date()) for x in m.index.difference(s.index)]
    out["solo_giornaliere_alpaca"] = len(s.index.symmetric_difference(grezze.index))
    out["buchi_oltre_5_giorni"] = [str(x.date()) for x, g in zip(y.index[1:], np.diff(y.index.values).astype("timedelta64[D]").astype(int)) if g > 5]
    out["mancanti"] = int(y[["Close", "Adj Close"]].isna().sum().sum())
    out["volume_zero"] = int((y["Volume"] <= 0).sum())
    out["doppi"] = int(y.index.duplicated().sum())
    out["mossa_massima"] = float(y["Close"].pct_change().abs().max())
    div = (y["Adj Close"].pct_change() - y["Close"].pct_change())
    ex = div[div > 0.001]
    out["dividendi_per_anno"] = {int(a): int(v) for a, v in ex.loc["1994":].groupby(ex.loc["1994":].index.year).size().items()}
    out["aggiustamento_negativo"] = int((div < -0.0005).sum())
    sc = (grezze["Close"] / y["Close"].reindex(grezze.index) - 1).abs()
    out["scarto_alpaca_yahoo_chiusura"] = {"mediano": float(sc.median()), "p99": float(sc.quantile(.99)), "massimo": float(sc.max())}
    u = (m["ultimo_grezzo"] / y["Close"].reindex(m.index) - 1).abs()
    out["scarto_ultimo_minuto_yahoo"] = {"mediano": float(u.median()), "p99": float(u.quantile(.99)), "massimo": float(u.max()), "oltre_0_5pct": [str(x.date()) for x in u[u > .005].index]}
    ora = m["ora1545"].str[11:16]
    attesa = np.where(m.index.strftime("%Y-%m-%d").isin(MEZZE), "12:44", "15:44")
    out["barre_non_delle_1544"] = {str(i.date()): o for i, o, a in zip(m.index, ora, attesa) if o != a}
    return out


if __name__ == "__main__":
    import json
    o = controlli()
    (QUI / "risultati" / "controlli_dati.json").write_text(json.dumps(o, indent=1))
    for k, v in o.items():
        t = str(v); print(k, t[:230])
