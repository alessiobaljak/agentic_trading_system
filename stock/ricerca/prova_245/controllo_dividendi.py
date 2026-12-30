"""Prova 245, controllo dei dati: nei 20 giorni fino a ogni segnale eseguito (V1), il rendimento totale del fondo comprato e di quello venduto secondo Alpaca («all») contro Yahoo («Adj Close»), 2017-2024."""
import time, warnings
import numpy as np
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.prova_245.comune import D, QUI
from stock.ricerca.prova_245.scarica import leggi

warnings.filterwarnings("ignore")


def main():
    import yfinance as yf
    o = pd.read_csv(QUI / "operazioni_V1.csv")
    S = sorted(set(o.comprato) | set(o.venduto))
    f = D / "yahoo_controllo.parquet"
    if not f.exists():
        d = yf.download(S, start="2016-10-01", end="2025-01-01", auto_adjust=False, progress=False, threads=False)["Adj Close"]
        vault.taglia(d).to_parquet(f)
    Y = pd.read_parquet(f)
    A = leggi("all"); A = A[A.s.isin(S) & (A.v > 0)].pivot(index="g", columns="s", values="c")
    Y.index = pd.DatetimeIndex(Y.index).tz_localize(None); Y = Y.reindex(A.index)
    righe = []
    for x in o.itertuples():
        t = A.index.get_loc(pd.Timestamp(x.entrata)) - 1
        e = {}
        for nome, s in (("comprato", x.comprato), ("venduto", x.venduto)):
            if s not in Y or not (Y[s].iloc[[t - 20, t]] > 0).all(): e[nome] = np.nan
            else: e[nome] = float(np.log(A[s].iloc[t] / A[s].iloc[t - 20]) - np.log(Y[s].iloc[t] / Y[s].iloc[t - 20]))
        righe.append(dict(entrata=x.entrata, comprato=x.comprato, venduto=x.venduto, diff_comprato=e["comprato"], diff_venduto=e["venduto"], netto=x.netto))
    r = pd.DataFrame(righe); r.to_csv(QUI / "controllo_dividendi.csv", index=False)
    r["d"] = r.diff_comprato - r.diff_venduto
    v = r.dropna(subset=["d"])
    print("coppie", len(r), "confrontabili", len(v))
    print("fondo comprato più basso in Alpaca che in Yahoo di oltre 0,3%:", int((v.d < -0.003).sum()), "; più alto di oltre 0,3%:", int((v.d > 0.003).sum()), "; mediana diff", round(float(v.d.median()), 5))


if __name__ == "__main__":
    main()
