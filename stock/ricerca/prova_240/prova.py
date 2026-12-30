"""Prova 240: uscita a -X% dal massimo, rientro a +Y% dal minimo. Uso: python3 -m stock.ricerca.prova_240.prova [conta]"""
import sys
from pathlib import Path

import pandas as pd

from stock.ricerca.prova_238 import motore as M

VERSIONI = [("V1", 0.20, 0.05), ("V2", 0.10, 0.05), ("V3", 0.20, 0.10)]


def segnale(close, giu, su):
    dentro, massimo, minimo, out = True, close.iloc[0], None, []
    for c in close.to_numpy():
        if dentro:
            massimo = max(massimo, c)
            if c <= (1 - giu) * massimo:
                dentro, minimo = False, c
        else:
            minimo = min(minimo, c)
            if c >= (1 + su) * minimo:
                dentro, massimo = True, c
        out.append(float(dentro))
    return pd.Series(out, index=close.index)


def versioni():
    spy = M.dati("SPY")
    return [dict(nome=n, titolo=f"-{round(100 * g)}% / +{round(100 * s)}%", d=spy, voluta=M.voluta_da(segnale(spy["Close"], g, s)),
                 base=0.0, parametri={"mercato": "SPY", "uscita": g, "rientro": s}) for n, g, s in VERSIONI]


def date(close, giu, su):
    cambi = segnale(close, giu, su).diff()
    return [f"* {'rientro' if x > 0 else 'uscita'} deciso alla chiusura del {t.date()}" for t, x in cambi[cambi != 0].dropna().loc["2016":].items()]


if __name__ == "__main__":
    close = M.dati("SPY")["Close"]
    if sys.argv[1:] == ["conta"]:
        for n, g, s in VERSIONI:
            d = segnale(close, g, s).diff()
            print(n, "uscite 16-24:", int((d.loc["2016":] < 0).sum()), "prima:", int((d.loc[:"2015"] < 0).sum()))
    else:
        extra = "## Date di uscita e rientro 2016-2024 (l'ordine è all'apertura del giorno dopo)\n" + "\n".join(
            f"### {n}\n" + "\n".join(date(close, g, s)) for n, g, s in VERSIONI)
        M.valuta(240, Path(__file__).parent, versioni(), info_1993=True, extra=extra,
                 note="**Solo 3 uscite di V1 nel 2016-2024: la prova ha pochissima forza statistica.** Qui le «operazioni» sono i periodi dentro il mercato.")
