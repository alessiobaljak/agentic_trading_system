"""Prova 65, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo V4 (tendenza dei fattori a 6 mesi, copertura SPY),
stesso codice di prova.py (importato, non modificato). Cambia solo la fine dei dati: Yahoo («Mozilla/5.0», come scarica.py) dei 6 fondi e dello SPY
fino all'11/12/2026, FRED DFF e DTB3 (file p6c). La serie parte dal primo segnale (come la prova) e si misura dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_065.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd
import requests

from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_065 import prova as P
from stock.ricerca.prova_065 import scarica as S

PROVA, V = 65, 4


def fondo(s: str) -> pd.DataFrame:
    f = DATI / f"chiuso_p65_yahoo_{s}.csv"
    if not f.exists():
        p1 = int(pd.Timestamp("2011-01-03", tz="UTC").timestamp()); p2 = int(pd.Timestamp("2026-12-12", tz="UTC").timestamp())
        r = requests.get(S.URL_YAHOO.format(s=s), params={"period1": p1, "period2": p2, "interval": "1d", "events": "div,splits"}, headers=S.AGENTE, timeout=60)
        r.raise_for_status()
        res = r.json()["chart"]["result"][0]
        q, adj = res["indicators"]["quote"][0], res["indicators"]["adjclose"][0]["adjclose"]
        ora = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert(res["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
        d = pd.DataFrame({"Open": q["open"], "High": q["high"], "Low": q["low"], "Close": q["close"], "AdjClose": adj, "Volume": q["volume"]}, index=ora)
        d.index.name = "Date"
        d = d[~d.index.duplicated()].dropna(subset=["Close"]).sort_index()
        d.to_csv(f)
    d = pd.read_csv(f, index_col=0, parse_dates=True).sort_index()
    d = d[d.index <= A.FINE].copy()
    d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
    return d


def carica() -> dict:
    spy = fondo("SPY").loc["2011-01-03":]
    strum = {s: fondo(s) for s in S.FONDI}
    strum["SPY"] = spy
    tassi = {n: pd.read_csv(DATI / f"p6c_fred_{n}.csv", index_col=0, parse_dates=True)[n] for n in ("DFF", "DTB3")}
    tassi = {n: t[t.index <= A.FINE] for n, t in tassi.items()}
    return {"SPY": spy, "strum": strum, **tassi}


def main() -> None:
    A.apri(PROVA)
    P.carica = carica
    d = P.carica()
    cache: dict = {}
    df, contr, pos, od = P.serie_variante(d, V, cache)
    spy = d["SPY"]["AdjClose"].pct_change()
    x = df.loc[P.INIZIO_GIUDIZIO:, "netto"]
    # controllo di lettura sul 2016-2024: V4 salvata contro ELENCO_PROVE.md (-0,23 / +0,9% / -14,0% / 50,4% su 2264 giorni)
    sv = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V4_tendenza_fattori_6m_netto"].dropna()
    cs = B.controllo_sviluppo(sv, spy, "C", posizione=pd.Series(True, index=sv.index))
    print("sviluppo (lettura C)", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1), round(cs["giorni_in_guadagno"] * 100, 1))
    com = sv.index.intersection(x[x.index <= "2024-12-31"].index)
    scarto = float((sv.reindex(com) - x.reindex(com)).abs().max())
    posiz = df["somma_assoluta"] > 0
    m = B.misura(x, spy, PROVA, "V4 (tendenza dei fattori a 6 mesi, copertura SPY)", "C", posizione=posiz.reindex(x.index))
    df.to_csv(P.RIS / "chiuso_V4_dal_primo_segnale.csv")
    B.salva(m, P.QUI, "Serie rifatta con `prova.serie_variante(d, 4, ...)` (netto di costi, prestito e interessi: i contanti rendono gia' dentro la serie), Yahoo fino all'11/12/2026.",
            f"Controllo: sul 2016-2024 la serie rifatta differisce dalla salvata al massimo di {scarto:.5f} al giorno (prezzi Yahoo riscaricati). "
            f"Giorni con posizione = giorni con somma assoluta dei pesi > 0 (la posizione e' quasi sempre aperta dopo il primo segnale).")


if __name__ == "__main__":
    main()
