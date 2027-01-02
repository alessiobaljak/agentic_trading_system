"""Prova di tenuta del programma: prezzi con metà delle ore bucate per cinque mesi (come il 2023) e offerte che finiscono il 13 dicembre 2020 (come il 2024). Deve girare, fermarsi da solo e non inventare guadagni."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar, offerte

veri, off_ = ar.minuti, offerte.minuti


def bucati(c, anni=None):
    d = veri(c, anni); h = (d.index.asi8 // (10 ** 6 if "us" in str(d.index.dtype) else 10 ** 9) // 3600).astype(np.int64); seme = sum(map(ord, c)); caso = ((h * 2654435761 + seme * 97) % 1000) < 500; n = (d.index - pd.Timedelta(hours=5)).hour; q = (d.index >= "2019-02-20") & (d.index < "2019-07-29") & caso & np.isin(n, range(6, 20)); return d[~q]


def corte(n, anni=None): d = off_(n, anni); return d[d.index < "2020-12-13"]


ar.minuti, offerte.minuti = bucati, corte
from forex.ricerca.prova_084.ricette import *

if __name__ == "__main__":
    for n in (1, 2, 3):
        r = ricetta(n); x = r["serie"]; y = pd.read_csv(QUI / f"serie_ricetta_{n}.csv", index_col=0, parse_dates=True)["netto"]; g = r["giorni"]; d = "2019-02-20"; e = "2019-07-29"; o = r["ordini"]
        print("ricetta", n, "nei mesi bucati: intera", round(100 * float((1 + y[d:e]).prod() - 1), 1), "bucata", round(100 * float((1 + x[d:e]).prod() - 1), 1), "anni", {int(a): round(100 * float(v), 1) for a, v in ((1 + x).groupby(x.index.year).prod() - 1).items()}, "leva dal 14 al 18 dicembre 2020", g.leva["2020-12-14":"2020-12-18"].round(2).tolist(), "ordini dopo il 16:", int((o.istante > "2020-12-16").sum()), "ordini nei mesi bucati", int(((o.istante > d) & (o.istante < e)).sum()))
