"""Prova 359: dati di casa comuni a scarico e calcolo (nessun rendimento). Solo fino al 31/12/2024."""
import importlib.util, re
from pathlib import Path
import numpy as np, pandas as pd

RIC = Path("/home/user/agentic_trading_system/stock/ricerca")
DATI = RIC / "dati"
P = DATI / "p359"
TMP = P / "tmp"
FINE = pd.Timestamp("2024-12-31")
_s = importlib.util.spec_from_file_location("conta359", RIC / "prova_359" / "conta.py")
CONTA = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CONTA)


def giorni_spy():
    """SPY di Yahoo: sedute dal 31/12/2015 al 31/12/2024, chiusura grezza e corretta."""
    d = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return d.loc["2015-12-31":"2024-12-31", ["Close", "Adj Close"]]


def barre():
    b = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    return b[(b.data <= FINE) & (b.dollari > 0)].sort_values(["col", "data"]).reset_index(drop=True)


def casi(b):
    """Le posizioni (tetto di 25 per finestra) con la loro serie `col`."""
    z = pd.read_csv(TMP / "casi.csv", parse_dates=["effettiva", "primo"], keep_default_na=False)
    z = z.sort_values(["effettiva", "milioni"], ascending=[True, False]).groupby("effettiva").head(25)
    prima = b.groupby("col").agg(simbolo=("simbolo", "first"), primo=("data", "first")).reset_index()
    z = z.merge(prima, on=["simbolo", "primo"], how="left")
    assert z.col.notna().all() and not z.duplicated(["effettiva", "col"]).any()
    return z.reset_index(drop=True)


def bacino(b, z):
    """Per ogni finestra le serie ammesse al segnale rimescolato, col quinto di scambi; e il quinto dei nomi veri."""
    nomi = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    from stock.ricerca.serie_piccole import FONDO
    fondi = set(nomi[nomi.str.contains(FONDO)].index)
    prove = {"CBX", "IGZ", "ZBZX"}
    primo = b.groupby("col").data.first()
    out, veri = {}, {}
    rank = {e: r for e, r, i, en in CONTA.finestre()}
    for e in sorted(z.effettiva.unique()):
        e = pd.Timestamp(e)
        r = rank[e]
        h = b[(b.data <= r) & (b.data > r - pd.Timedelta(120, "D"))]
        u = h.groupby("col").tail(1).set_index("col")[["simbolo", "data", "c_r"]]
        u["med"] = h.groupby("col").tail(20).groupby("col").dollari.median()
        p0 = primo.reindex(u.index)
        vecchia = (p0 < r - pd.Timedelta(365, "D")) | (p0 <= pd.Timestamp("2016-01-08"))
        via = u.simbolo.isin(fondi | prove) | ((u.simbolo == "IBO") & (r.year <= 2018))
        u = u[(u.data >= r - pd.Timedelta(5, "D")) & (u.c_r >= 5) & (u.med >= 2e6) & vecchia & ~via]
        tagli = np.quantile(u.med, [0.2, 0.4, 0.6, 0.8])
        u = u.assign(quinto=np.searchsorted(tagli, u.med, side="right"))
        x = z[z.effettiva == e]
        u = u[~u.index.isin(x.col)]
        out[e] = u[["simbolo", "quinto"]]
        veri[e] = np.searchsorted(tagli, x.milioni.to_numpy() * 1e6, side="right")
    return out, veri
