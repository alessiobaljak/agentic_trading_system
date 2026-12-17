"""Prova 75, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo V2 (SPY secondo la direzione della Fed, orizzonte 63 giorni),
stesso codice di prova.py (importato, non modificato). Cambia solo la fine dei dati: SPY da Yahoo («Mozilla/5.0») e DFF da FRED (file `chiuso_yahoo_SPY.csv`
e `p6c_fred_DFF.csv`, stesse fonti di scarica.py) fino all'11/12/2026; contanti con i tassi DTB3 fino all'11/12/2026. La prima decisione e' quella comune a
tutte le varianti (come nella prova). La serie parte dal primo ordine e si misura dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_075.chiuso_2025_2026"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_075 import prova as P

PROVA, NOME = 75, "V2"


def carica():
    spy = pd.read_csv(DATI / "chiuso_yahoo_SPY.csv", index_col=0, parse_dates=True)
    spy = spy[(spy.index >= "2006-01-01") & (spy.index <= A.FINE)][["Open", "Close", "AdjClose"]]
    f = pd.read_csv(DATI / "p6c_fred_DFF.csv"); f.columns = ["data", "v"]
    f = pd.Series(pd.to_numeric(f["v"], errors="coerce").to_numpy(), index=pd.to_datetime(f["data"]))
    f = f[f.index <= A.FINE]
    cal = spy.index
    dff = f.reindex(f.index.union(cal)).ffill().reindex(cal)
    return cal, spy, None, dff


def main() -> None:
    A.apri(PROVA)
    cal, spy, ief, dff = carica()
    c = A.contanti(cal)
    spy_r = spy["AdjClose"].pct_change()
    quote = {n: P.quote_decisioni(n, dff) for n in P.VARIANTI}
    fm = P.fine_mese(cal)
    prima = min(i for i in fm if all(np.isfinite(q["q"].iloc[i]) for q in quote.values()))
    sim = P.simula(cal, spy, None, dff, c, quote[NOME], inizio_i=prima)
    x = sim["rend"]
    x.to_csv(P.RIS / "chiuso_V2_dal_primo_ordine.csv")
    sv = pd.read_csv(P.RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True)[NOME].dropna()
    sv = sv[sv.index >= P.INIZIO]
    cs = B.controllo_sviluppo(sv, spy_r, "C", posizione=sim["q"].reindex(sv.index) > 0)
    print("sviluppo (lettura C)", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1), round(cs["giorni_in_guadagno"] * 100, 1), cs["giorni_con_posizione"])
    xi = x[x.index >= P.INIZIO]
    m = B.misura(xi, spy_r, PROVA, "V2 (SPY secondo la direzione della Fed, orizzonte 63 giorni)", "C", posizione=sim["q"].reindex(xi.index) > 0)
    com = sv.index.intersection(x[x.index <= "2024-12-31"].index)
    scarto = float((sv.reindex(com) - x.reindex(com)).abs().max())
    cambi25 = [d for d in sim["cambi"] if d >= pd.Timestamp("2025-01-02")]
    B.salva(m, P.QUI, "Serie rifatta con `prova.quote_decisioni` e `prova.simula` (V2); SPY e DFF fino all'11/12/2026; i contanti rendono dentro la serie (fuori = DTB3).",
            f"Cambi di quota dal 2/1/2025: {len(cambi25)}. Controllo: sul 2016-2024 la serie rifatta differisce dalla salvata al massimo di {scarto:.6f} al giorno. "
            f"Giorni con posizione = giorni con la quota sullo SPY > 0 (fuori = contanti).")


if __name__ == "__main__":
    main()
