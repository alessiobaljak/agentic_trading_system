"""Prova 306: conteggio delle banche per anno alla formazione. Nessun rendimento. Scrive conteggio_banche.csv.
Uso: python3 -m stock.ricerca.prova_306.conteggio"""
import glob
from pathlib import Path
import pandas as pd
from stock.ricerca.serie_complete import barre, attacca_serie

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_306")
D = QUI.parent / "dati"
SIC = ["6021", "6022", "6035", "6036"]


def banche_sec():
    s = pd.concat([pd.read_parquet(f, columns=["cik", "sic", "filed"]) for f in sorted(glob.glob(str(D / "conti" / "*.parquet")))])
    return s[s.sic.isin(SIC)].groupby("cik").filed.min()          # primo deposito come banca (AAAAMMGG)


def formazioni():
    s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).Date
    s = s[(s >= "2016-01-01") & (s <= "2024-12-31")]
    a = s[s.dt.month == 4].groupby(s.dt.year).first()
    return s.reset_index(drop=True), a


def universo():
    """Una riga per formazione e società: la serie più scambiata, con prezzo e mediana presi dalle 20 sedute PRIMA del giorno di formazione."""
    cal, forma = formazioni(); B = banche_sec(); p = barre(["col", "simbolo", "data", "c_r", "dollari"]); R = []
    for anno, g in forma.items():
        sed = cal[cal < g].iloc[-20:]; x = p[p.data.isin(sed)].sort_values(["col", "data"])
        u = x.groupby("col").agg(simbolo=("simbolo", "first"), data=("data", "max"), prezzo=("c_r", "last"), mediana=("dollari", "median"), sedute=("data", "size")).reset_index()
        u = u[(u.data == sed.iloc[-1]) & (u.sedute >= 15)]
        u = attacca_serie(u); u = u[u.cik.notna() & u.cik.isin(B.index)].copy(); u["cik"] = u.cik.astype("int64")
        u = u[u.cik.map(B) < g.strftime("%Y%m%d")]
        u["anno"], u["formazione"] = anno, g
        R.append(u[(u.prezzo >= 5) & (u.mediana >= 1e6)].sort_values("mediana", ascending=False).drop_duplicates("cik"))
    return pd.concat(R, ignore_index=True)


if __name__ == "__main__":
    U = universo()
    U.to_csv(QUI / "conteggio_banche.csv", index=False)
    print(U.groupby(["anno", "formazione"]).size().to_string())
    print("società diverse:", U.cik.nunique())
