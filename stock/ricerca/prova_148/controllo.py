"""Prova 148, passo 7: controllo dei dati PRIMA di ogni rendimento della strategia: conferma del prezzo sul legame modulo -> simbolo,
barre all'ingresso, fondi usciti, distribuzioni e chiusure Alpaca contro Yahoo, date. Scrive dati/eventi_controllati.csv e
dati/yahoo_confronto.csv. Lancio: python3 -B -W ignore -m stock.ricerca.prova_148.controllo"""
import time
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"


def barre(sim, asof, agg) -> pd.DataFrame:
    return pd.read_csv(DATI / "prezzi" / f"{sim}_{asof}_{agg}.csv", index_col=0, parse_dates=True)


def calendario() -> pd.DatetimeIndex:
    return pd.read_csv(DATI / "yahoo_SPY.csv", index_col=0, parse_dates=True).loc["2016-01-01":].index


def conferma(raw, righe, D) -> tuple[float, int]:
    """Il prezzo nei «fails» è la chiusura della seduta prima: scarto mediano dalla chiusura grezza, righe entro un anno dall'evento."""
    r = righe[(righe.data >= D - pd.Timedelta(days=365)) & (righe.data <= D + pd.Timedelta(days=180)) & (righe.prezzo > 0)]
    scarti = []
    for g, p in zip(r.data, r.prezzo):
        i = raw.index.searchsorted(g) - 1
        if i >= 0 and (g - raw.index[i]).days <= 7:
            scarti.append(abs(raw.c.iloc[i] / p - 1))
    return (float(np.median(scarti)), len(scarti)) if scarti else (np.nan, 0)


def legami():
    t = pd.read_csv(QUI / "eventi_legati.csv", keep_default_na=False, parse_dates=["quando"])
    f = pd.read_csv(DATI / "ftd_usati.csv", dtype={"cusip": str, "simbolo": str, "nome": str}, parse_dates=["data"])
    cal = calendario()
    righe = []
    for r in t.itertuples():
        out = dict(esito="senza simbolo", scarto=np.nan, n_ftd=0, ingresso="", prima="", ultima="", buco=0)
        if r.simbolo:
            a = str(r.quando.date())
            raw = barre(r.simbolo, a, "raw")
            D = r.quando.normalize()
            p = int(cal.searchsorted(D, side="right"))
            ing = cal[p] if p < len(cal) else None
            if ing is None:
                out["esito"] = "ingresso dopo il 2024"
            elif not len(raw) or ing not in raw.index:
                out["esito"] = "nessuna barra all'ingresso"
            else:
                righe_f = f[(f.simbolo == r.simbolo)]
                if r.cusip and len(str(r.cusip)) == 9 and (righe_f.cusip == r.cusip).any():
                    righe_f = righe_f[righe_f.cusip == r.cusip]
                elif r.via == "nome nei fails":
                    righe_f = righe_f[righe_f.cusip == r.cusip]
                sc, n = conferma(raw, righe_f, D)
                dopo = raw.index[raw.index >= ing]
                pos = cal.get_indexer(dopo[:127])
                out.update(scarto=sc, n_ftd=n, ingresso=str(ing.date()), prima=str(raw.index[0].date()), ultima=str(raw.index[-1].date()),
                           buco=int(np.diff(pos).max()) - 1 if len(pos) > 1 else 0)
                out["esito"] = "ok" if n and sc <= 0.05 else ("senza prezzo di conferma" if not n else "prezzo non confermato")
        righe.append(out)
    t = pd.concat([t, pd.DataFrame(righe)], axis=1)
    t.to_csv(DATI / "eventi_controllati.csv", index=False)
    return t


def yahoo(simboli) -> dict:
    import yfinance as yf
    (DATI / "yahoo").mkdir(exist_ok=True)
    out = {}
    for s in simboli:
        f = DATI / "yahoo" / f"{s}.csv"
        if not f.exists():
            d = yf.download(s, start="2016-01-01", end="2025-01-01", progress=False, auto_adjust=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            if len(d):
                d = vault.taglia(d.rename(columns={"Adj Close": "AdjClose"}))
            d.to_csv(f)
            time.sleep(1.0)
        d = pd.read_csv(f, index_col=0, parse_dates=True)
        if len(d):
            out[s] = d
    return out


def confronto(t):
    ok = t[t.esito == "ok"]
    y = yahoo(sorted(set(ok.simbolo)))
    righe = []
    for s, g in ok.groupby("simbolo"):
        if s not in y:
            continue
        a = str(g.quando.iloc[0].date())
        raw, adj = barre(s, a, "raw"), barre(s, a, "all")
        j = pd.DataFrame({"ar": raw.c, "aa": adj.c}).join(y[s][["Close", "AdjClose"]], how="inner").dropna()
        for anno, x in j.groupby(j.index.year):
            if len(x) < 40:
                continue
            fa, fy = x.aa / x.ar, x.AdjClose / x.Close
            righe.append(dict(simbolo=s, anno=anno, giorni=len(x), dist_alpaca=float(fa.iloc[-1] / fa.iloc[0] - 1),
                              dist_yahoo=float(fy.iloc[-1] / fy.iloc[0] - 1), scarto_chiusure=float((x.ar / x.Close - 1).abs().median())))
    c = pd.DataFrame(righe)
    c.to_csv(DATI / "yahoo_confronto.csv", index=False)
    return c, len(y)


def main():
    t = legami()
    print(t.esito.value_counts().to_dict())
    print("ok con buco > 20 sedute nelle 126 dopo:", int(((t.esito == "ok") & (t.buco > 20)).sum()))
    c, ny = confronto(t)
    sp = c[c.scarto_chiusure < 0.02]                       # gli anni con frazionamenti hanno un'altra scala
    diff = sp.dist_alpaca - sp.dist_yahoo
    print("simboli su Yahoo", ny, "di", t[t.esito == "ok"].simbolo.nunique(), "anni-fondo", len(c), "di cui comparabili", len(sp))
    print("distribuzione media annua Alpaca %.4f Yahoo %.4f; |diff|>1 punto: %d; Alpaca<Yahoo di 1 punto: %d; di più: %d" % (
        sp.dist_alpaca.mean(), sp.dist_yahoo.mean(), (diff.abs() > 0.01).sum(), (diff < -0.01).sum(), (diff > 0.01).sum()))
    print("anni-fondo con scarto chiusure mediano >= 2%:", int((c.scarto_chiusure >= 0.02).sum()), " sopra 0,2%:", int((c.scarto_chiusure > 0.002).sum()))


if __name__ == "__main__":
    main()
