"""Prova 366: candidati confermati con Alpaca (nessun rendimento). Scrive casi.parquet."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/dati/p366/tmp")
sys.path.insert(0, "/home/user/agentic_trading_system")
from candidati import T  # noqa: E402
from scarica import societa  # noqa: E402
from stock.ricerca.rettifiche import ELENCO  # noqa: E402


def leggi(adj, anno):
    d = pd.read_parquet(T / f"g_{adj}_{anno}.parquet")
    return d[d.v > 0].drop_duplicates(["sim", "data"]).sort_values(["sim", "data"])


def main():
    q = societa().rename(columns={"simbolo": "sim"})
    E = pd.read_csv(ELENCO, keep_default_na=False)
    E = {s: list(pd.to_datetime(g.giorno)) for s, g in E.groupby("simbolo")}
    fuori = {"senza controllo Alpaca": 0, "altra societa (chiusura diversa)": 0, "salita sotto 45%": 0, "data in rettifiche": 0, "nessuna barra in T": 0}
    uscita = []
    for anno, g in q.groupby(q["T"].dt.year):
        s, r = leggi("split", anno), leggi("raw", anno)
        x = s.merge(r, on=["sim", "data"], suffixes=("_s", "_r")).sort_values(["sim", "data"])
        gg = x.groupby("sim")
        x["c5_s"] = gg.c_s.shift(5)
        x["d5"] = gg.data.shift(5)
        x.loc[(x.data - x.d5).dt.days > 10, "c5_s"] = np.nan
        k = g.merge(x[["sim", "data", "c_s", "c_r", "c5_s"]].rename(columns={"c_r": "cr_al"}), on=["sim", "data"], how="left")
        t = x[["sim", "data", "o_r", "h_r", "l_r", "c_r", "o_s", "c_s"]].rename(
            columns={"data": "T", "o_r": "oT", "h_r": "hT", "l_r": "lT", "c_r": "cT", "o_s": "oTs", "c_s": "cTs"})
        k = k.merge(t, on=["sim", "T"], how="left")
        a = k.c5_s.isna() | k.cr_al.isna()
        fuori["senza controllo Alpaca"] += int(a.sum())
        k = k[~a]
        a = (k.cr_al / k.c_r - 1).abs() > 0.05
        fuori["altra societa (chiusura diversa)"] += int(a.sum())
        k = k[~a]
        a = k.c_s / k.c5_s < 1.45
        fuori["salita sotto 45%"] += int(a.sum())
        k = k[~a]
        a = np.array([any(r_.data - pd.Timedelta(days=8) < d <= r_.T_ for d in E.get(r_.sim, [])) for r_ in k.rename(columns={"T": "T_"}).itertuples()], bool)
        fuori["data in rettifiche"] += int(a.sum())
        k = k[~a]
        a = k.oT.isna()
        fuori["nessuna barra in T"] += int(a.sum())
        k = k[~a]
        uscita.append(k)
    k = pd.concat(uscita)
    fatt = k.cT / k.cTs
    fatt = fatt.where((fatt - 1).abs() > 0.004, 1.0)
    k["fatt"] = fatt
    k["chiusura_prima"] = k.c_s * fatt  # chiusura di T-1 nei prezzi grezzi di T
    k["chiusura_prima"] = k.chiusura_prima.where((k.chiusura_prima / k.cr_al - 1).abs() > 0.006, k.cr_al)  # senza frazionamento: la grezza esatta
    k = k.drop_duplicates(["sim", "T"]).reset_index(drop=True)
    k[["sim", "col", "data", "T", "med", "c_r", "chiusura_prima", "fatt", "oT", "hT", "lT", "cT"]].to_parquet(T / "casi.parquet")
    print("casi confermati", len(k), "| scartati", fuori)
    print("per anno", k.groupby(k["T"].dt.year).size().to_dict())
    print("con fattore diverso da 1 fra T-1 e T:", int((((k.chiusura_prima / k.cr_al) - 1).abs() > 0.02).sum()))
    for m, nome in ((0.7, "70%"), (0.8, "80%")):
        h = k[k.lT <= k.chiusura_prima * m]
        print("minimo del giorno sotto", nome, len(h), h.groupby(h["T"].dt.year).size().to_dict())


if __name__ == "__main__":
    main()
