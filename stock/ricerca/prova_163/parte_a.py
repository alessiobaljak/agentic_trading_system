"""Prova 163, parte A: quanto sono regolari i fondi che rendono interessi (REGOLE.md). Uso: python3 -m stock.ricerca.prova_163.parte_a"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import taglia
RIS = Path(__file__).with_name("risultati")
BASI = "BIL SHV SGOV USFR TFLO MINT ICSH GSY JPST PULS VNLA FLOT JAAA ICLO BKLN SRLN MNA ARB QAI BTAL DBMF".split()


def rend():
    d = dc.giornalieri_yahoo(BASI, "2009-01-01"); out = {}
    for s, x in d.items():
        col = next(c for c in x.columns if c.replace(" ", "").lower() == "adjclose"); out[s] = x[col].astype(float).pct_change()
    return pd.DataFrame(out)


def riga(x):
    x = x.dropna(); v = (1 + x).cumprod(); a = (1 + x).groupby(x.index.year).prod() - 1; f = lambda p: 100 * (((1 + x).groupby(x.index.to_period(p)).prod() - 1) > 0).mean()
    return dict(dal=str(x.index[0].date()), n=len(x), annuo=100 * (v.iloc[-1] ** (252 / len(x)) - 1), osc=100 * x.std() * 252 ** .5, giorni=100 * (x > 1e-9).mean(), giorni_non_giu=100 * (x > -1e-9).mean(), sett=f("W"), mesi=f("M"),
                peggiore=100 * x.min(), discesa=100 * (v / v.cummax().clip(lower=1) - 1).min(), anni_neg=int((a < 0).sum()))


if __name__ == "__main__":
    pd.set_option("display.width", 220, "display.max_columns", 20)
    R = taglia(rend()); R.to_csv(RIS / "basi_sviluppo.csv"); T = pd.DataFrame({s: riga(R[s]) for s in R}).T; T.to_csv(RIS / "tabella_a.csv"); print(T.to_string(float_format=lambda z: f"{z:.2f}"))
    print("\nultimi due anni di sviluppo (2023-2024)"); print(pd.DataFrame({s: riga(R[s].loc["2023":]) for s in R}).T[["annuo", "giorni", "sett", "mesi", "peggiore", "discesa"]].to_string(float_format=lambda z: f"{z:.2f}"))
