"""Prova 266: aperture di SPY e SSO, giunzione di SMH e OIH (dicembre 2011), periodo chiuso."""
import pandas as pd
from stock.ricerca.prova_266.controllo_dati import leggi, DATI
from stock.ricerca.vault import controlla_serie

if __name__ == "__main__":
    spy, sso = leggi(DATI / "SPY.csv").loc["2015-12-01":], leggi(DATI / "p266" / "SSO.csv").loc["2015-12-01":]
    controlla_serie(spy, prova=266); controlla_serie(sso, prova=266)
    for nome, col in (("notte", None), ("chiusura", "c")):
        if col is None:
            d = (sso.Open / sso.Close.shift(1) - 1) - 2 * (spy.Open / spy.Close.shift(1) - 1)
        else:
            d = sso["Adj Close"].pct_change() - 2 * spy["Adj Close"].pct_change()
        print(nome, "scarto SSO - 2xSPY: medio ass", round(float(d.abs().mean()), 5), "max", round(float(d.abs().max()), 4),
              d.abs().idxmax().date(), "giorni >1%:", int((d.abs() > 0.01).sum()))
    xlk = leggi(DATI / "p266" / "XLK.csv")["Adj Close"].pct_change()
    for s in ("SMH", "OIH"):
        r = leggi(DATI / "p266" / f"{s}.csv")["Adj Close"].pct_change().loc["2011-12-16":"2011-12-27"]
        print(s, "max ass rend 16-27/12/2011:", round(float(r.abs().max()), 4))
