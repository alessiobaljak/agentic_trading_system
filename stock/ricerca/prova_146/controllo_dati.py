"""Prova 146: controllo dei dati (nessun rendimento di variante). Scrive risultati/controllo_dati.csv.
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_146.controllo_dati"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
COMUNI = QUI.parent / "dati"


def yahoo(s):
    d = pd.read_csv(COMUNI / ("SPY.csv" if s == "SPY" else "p28_yahoo_IEF.csv"), index_col=0, parse_dates=True)
    return d.rename(columns={"Adj Close": "AdjClose"})


def principale():
    RIS.mkdir(exist_ok=True)
    spy, ief = yahoo("SPY"), yahoo("IEF")
    cal = spy.index[spy.index >= ief.index[0]]
    print("IEF dal", ief.index[0].date(), "| giorni SPY senza IEF:", len(cal.difference(ief.index)), "| IEF senza SPY:", len(ief.index.difference(cal)),
          "| doppioni:", int(spy.index.duplicated().sum() + ief.index.duplicated().sum()), "| fine:", spy.index[-1].date(), ief.index[-1].date())
    righe = []
    p = pd.read_csv(DATI / "alpaca_1545.csv", parse_dates=["data"])
    ops = json.loads((DATI / "operazioni.json").read_text())
    for s, y in (("SPY", spy), ("IEF", ief)):
        y = y.reindex(cal)
        print(s, "vuoti AdjClose/Open/Close:", int(y[["AdjClose", "Open", "Close"]].isna().sum().sum()))
        f = y["AdjClose"] / y["Close"]
        div = ((f / f.shift(1) - 1) > 1e-4)
        al = pd.read_csv(DATI / f"alpaca_{s}_all.csv", index_col=0, parse_dates=True)
        gr = pd.read_csv(DATI / f"alpaca_{s}_raw.csv", index_col=0, parse_dates=True)
        j = y.loc["2016-01-01":]
        print(s, "giorni di Yahoo senza Alpaca:", len(j.index.difference(al.index)), "| di Alpaca senza Yahoo:", len(al.index.difference(j.index)))
        q = p[p.simbolo == s].set_index("data").reindex(j.index)
        scarto = q["prezzo"] / j["Close"] - 1
        print(s, "15:45 mancanti:", int(q["prezzo"].isna().sum()), "| scarto 15:45/chiusura: mediano %.4f, massimo %.4f, giorni oltre 1%%: %d"
              % (scarto.abs().median(), scarto.abs().max(), (scarto.abs() > .01).sum()))
        nd = [o for o in ops.get("cash_dividends", []) if o["symbol"] == s]
        for a, g in j.groupby(j.index.year):
            ry = g["AdjClose"].iloc[-1] / y["AdjClose"].loc[: g.index[0]].iloc[-2] - 1
            prima = al["Close"].loc[: g.index[0]]
            ra = al["Close"].reindex(g.index).iloc[-1] / (prima.iloc[-2] if len(prima) > 1 else prima.iloc[0]) - 1
            gy = y.reindex(y.index)
            righe.append({"fondo": s, "anno": a, "yahoo": ry, "alpaca": ra, "scarto_punti": 100 * (ra - ry),
                          "dividendi_yahoo": int(div.loc[g.index].sum()), "dividendi_alpaca": sum(o["ex_date"][:4] == str(a) for o in nd),
                          "max_scarto_chiusura_grezza": float((gr["Close"].reindex(g.index) / g["Close"] - 1).abs().max())})
    t = pd.DataFrame(righe)
    t.to_csv(RIS / "controllo_dati.csv", index=False, float_format="%.5f")
    print(t.round(4).to_string(index=False))


if __name__ == "__main__":
    principale()
