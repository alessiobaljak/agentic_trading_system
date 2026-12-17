"""Prova 67, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo V2 (uscite dall'S&P 500 vendute allo scoperto, coperte con lo
SPY per beta), stesso codice di prova.py ed eventi.py (importato, non modificato). Cambia solo la fine dei dati: la pagina Wikipedia gia' scaricata
(action=raw, 15/12/2026) con gli eventi fino all'11/12/2026, barre Alpaca dei simboli fino all'11/12/2026, SPY da Yahoo, tassi FRED.
Gli eventi sono tutti quelli 2016-2026; la serie parte dal primo ordine e si misura dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_067.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_067 import eventi as V
from stock.ricerca.prova_067 import prova as P

PROVA, VAR = 67, 2
_cache: dict = {}


def _yahoo(nome: str) -> pd.DataFrame:
    d = pd.read_csv(DATI / f"chiuso_yahoo_{nome}.csv", index_col=0, parse_dates=True).sort_index()
    d = d.rename(columns={"AdjClose": "Adj Close"})
    return d[d.index <= A.FINE]


def calendario():
    s = _yahoo("SPY")
    return s.index[s.index >= V.CAL_DA]


def barre(simbolo: str) -> pd.DataFrame:
    """Come eventi.barre ma fino all'11/12/2026."""
    if simbolo in _cache:
        return _cache[simbolo]
    try:
        d = dc.barre_alpaca(simbolo, "1Day", "2015-01-01", "2026-12-12")
    except Exception:
        d = None
    if d is None or len(d) == 0:
        out = pd.DataFrame()
    else:
        d = vault.taglia(d)
        d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
        d = d[~d.index.duplicated()].sort_index()
        out = d[(d["Open"] > 0) & (d["Close"] > 0)]
    _cache[simbolo] = out
    return out


def indice_spy(cal):
    d = _yahoo("SPY").reindex(cal)
    return {"O": (d["Open"] * d["Adj Close"] / d["Close"]).to_numpy(float), "C": d["Adj Close"].to_numpy(float)}


def tasso(nome, cal):
    t = pd.read_csv(DATI / f"p61_fred_{nome}.csv", index_col=0, parse_dates=True)[nome]
    n = pd.read_csv(DATI / "chiuso_fred_DTB3.csv"); n.columns = ["d", "t"]
    n = pd.to_numeric(n["t"], errors="coerce").set_axis(pd.to_datetime(n["d"]))
    s = pd.concat([t[t.index <= "2024-12-31"], n[n.index > "2024-12-31"]]).dropna().sort_index()
    s = s[~s.index.duplicated()]
    return (s.reindex(s.index.union(cal)).ffill().reindex(cal) / 100.0).to_numpy(float)


def main() -> None:
    A.apri(PROVA)
    cg.attiva()
    V.FINE_E = A.FINE
    V.calendario, V.barre = calendario, barre
    P.indice_spy, P.tasso = indice_spy, tasso
    cal, spy, ev = P.preparazione()
    n = len(cal)
    dtb3 = P.tasso("DTB3", cal)
    ten, info = P.piano(VAR, ev, n, spy)
    sim, _ = P.simula(VAR, ten, cal, spy, dtb3)
    sim.to_csv(P.RIS / "chiuso_V2_2016_2026.csv")
    spy_ret = pd.Series(spy["C"], index=cal).pct_change()
    sv = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V2"].dropna()
    cs = B.controllo_sviluppo(sv, spy_ret, "C", posizione=pd.Series(True, index=sv.index))
    print("sviluppo (lettura C)", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1))
    x = sim["netto"]
    pos = sim["posizioni"] > 0
    m = B.misura(x, spy_ret, PROVA, "V2 (uscite dall'S&P 500 corte, copertura SPY per beta)", "C", posizione=pos)
    n25 = sum(1 for q in ten if cal[q["tin"]] >= pd.Timestamp("2025-01-02"))
    B.salva(m, P.QUI, "Serie rifatta con `prova.piano` e `prova.simula` (V2); eventi della pagina Wikipedia (scaricata il 15/12/2026) fino all'11/12/2026, barre Alpaca fino all'11/12/2026; netto di costi e prestito, interessi sui contanti dentro la serie.",
            f"Eventi tenuti in tutto: {info['tenuti']} (con ingresso dal 2/1/2025: {n25}). Lettura sul 2016-2024: Sharpe {cs['sharpe_oltre_contanti']:.2f}, annuo {cs['annuo_conto']*100:.1f}%, discesa {cs['discesa_max']*100:.1f}%. "
            f"Giorni con posizione = giorni con almeno un evento aperto.")


if __name__ == "__main__":
    main()
