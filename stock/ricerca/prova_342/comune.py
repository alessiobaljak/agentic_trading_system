"""Prova 342: cose comuni (cartelle, calendario, barre, serie di una società)."""
from pathlib import Path
import numpy as np, pandas as pd

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"
D = DATI / "p342"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FINE = pd.Timestamp("2024-12-31")


def calendario():
    x = pd.read_csv(DATI / "alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz")
    K = pd.DatetimeIndex(pd.to_datetime(x.ora.astype(str).str[:10])).astype("datetime64[ns]")
    return K[(K >= "2016-01-01") & (K <= FINE)]


def barre():
    """Tutte le barre (senza quelle a scambi zero), ordinate, con la mediana dei dollari delle 63 sedute fino a quel giorno."""
    B = pd.read_parquet(DATI / "barre_tutte.parquet")
    B = B[(B.dollari > 0) & (B.data <= FINE) & (B.c_r > 0) & (B.c_a > 0)].sort_values(["col", "data"]).reset_index(drop=True)
    B["data"] = B.data.astype("datetime64[ns]")
    B["med"] = B.groupby("col", sort=False).dollari.rolling(63, min_periods=20).median().reset_index(level=0, drop=True)
    return B


def prova_di_borsa(col, data):
    base = col.split("~")[0]
    return base in ("CBX", "IGZ", "ZBZX") or (base == "IBO" and data.year <= 2018)


def legame():
    L = pd.read_parquet(DATI / "legame_tutte.parquet")
    L["da"] = L.da.astype("datetime64[ns]"); L["a"] = L.a.astype("datetime64[ns]")
    return L


def serie_di(casi, B, K, g="seduta_prima"):
    """Per ogni riga (cik, giorno) la serie della società più scambiata che quel giorno (o nei 7 giorni prima) ha una barra."""
    L = legame()[["col", "cik", "da", "a"]]
    m = casi[["adsh", "cik", g]].merge(L, on="cik")
    m = m[(m[g] >= m.da) & (m[g] <= m.a)]
    m = pd.merge_asof(m.sort_values(g), B[["col", "data", "simbolo", "c_r", "med"]].sort_values("data"), left_on=g, right_on="data", by="col", tolerance=pd.Timedelta(7, "D"))
    m = m.dropna(subset=["c_r"])
    m = m[[not prova_di_borsa(c, d) for c, d in zip(m.col, m.data)]]
    return m.sort_values("med", ascending=False).drop_duplicates(["adsh"])[["adsh", "col", "simbolo", "c_r", "med"]]
