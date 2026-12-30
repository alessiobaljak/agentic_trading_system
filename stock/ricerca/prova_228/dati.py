"""Prova 228: scarica XLU, VTI, SSO (Yahoo, fino al 31/12/2024) e controlla i dati. Nessun rendimento della strategia."""
import sys
from pathlib import Path
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parents[2]))
from stock.ricerca import vault

DATI = QUI.parent / "dati"
MIEI = DATI / "p228"
SCARICATI = ["XLU", "VTI", "SSO"]


def carica() -> dict:
    MIEI.mkdir(exist_ok=True)
    out = {}
    for s in SCARICATI + ["SPY"]:
        f = DATI / "SPY.csv" if s == "SPY" else MIEI / f"yahoo_{s}.csv"
        if not f.exists():
            import yfinance as yf
            d = yf.download(s, start="2014-11-01", end="2025-01-01", progress=False, auto_adjust=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            if d.empty:
                raise SystemExit(f"nessun dato per {s}")
            vault.taglia(d).to_csv(f)
        d = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True))
        d = d[d.index >= "2014-11-01"].rename(columns={"Adj Close": "AdjClose"})
        d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
        out[s] = d
    return out


def controlla(p: dict) -> list:
    guai, cal = [], p["SPY"].index
    for s, d in p.items():
        vault.controlla_serie(d, prova=None)
        v = d[["Open", "High", "Low", "Close", "AdjClose"]]
        r = d["AdjClose"].pct_change()
        fattore = (d["AdjClose"] / d["Close"]).pct_change()
        righe = {"sedute mancanti": len(cal.difference(d.index)), "sedute in più": len(d.index.difference(cal)),
                 "doppie": int(d.index.duplicated().sum()), "vuoti o non positivi": int((v.isna() | (v <= 0)).sum().sum()),
                 "apertura fuori da minimo e massimo": int(((d.Open > d.High * 1.001) | (d.Open < d.Low * 0.999)).sum()),
                 "salti oltre 25%": int((r.abs() > 0.25).sum()), "volume zero": int((d.Volume <= 0).sum())}
        stacchi = int((fattore[d.index >= "2016-01-01"] > 2e-4).sum())
        print(f"{s}: {d.index[0].date()}..{d.index[-1].date()} n={len(d)} dividendi 2016-24={stacchi} "
              + " ".join(f"[{k}={n}]" for k, n in righe.items() if n))
        guai += [f"{s}: {k} {n}" for k, n in righe.items() if n]
        if not 30 <= stacchi <= 40:
            guai.append(f"{s}: dividendi {stacchi}, attesi circa 36")
    return guai


if __name__ == "__main__":
    g = controlla(carica())
    print("guai:", g or "nessuno")
    pd.DataFrame({"guaio": g or ["nessuno"]}).to_csv(QUI / "controllo_dati.csv", index=False)
