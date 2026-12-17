"""Prova 73, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo V4 (quattro fondi TLT, GLD, DBC, UUP, gamba netta), stesso codice
di prova.py (importato, non modificato). Cambia solo la fine dei dati: i quattro fondi e lo SPY da Yahoo («Mozilla/5.0», stessa fonte di scarica.py, file gia'
scaricati dalle prove 60 e 61 fino all'11/12/2026, `dati/p6c_yahoo_*`), FRED DFF e DTB3 (`p6c_fred_*`), contanti con i tassi fino all'11/12/2026.
La serie e' la gamba netta (la differenza dallo SPY tenuto al 100%): gia' oltre i contanti. Parte dal primo ordine e si misura dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_073.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_073 import prova as P

PROVA, V = 73, 4


def _fondo(s: str) -> pd.DataFrame:
    d = pd.read_csv(DATI / f"p6c_yahoo_{s}.csv", index_col=0, parse_dates=True).sort_index()
    d = d[d.index <= A.FINE].copy()
    d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
    return d


def carica() -> dict:
    spy = _fondo("SPY").loc["2007-01-03":A.FINE]
    f = {s: _fondo(s) for s in P.QUATTRO}
    tassi = {n: pd.read_csv(DATI / f"p6c_fred_{n}.csv", index_col=0, parse_dates=True)[n].loc[:A.FINE] for n in ("DFF", "DTB3")}
    return {"SPY": spy, "fondi": f, **tassi}


def main() -> None:
    A.apri(PROVA)
    P.contanti_giornalieri = A.contanti
    d = carica()
    # ultimo giorno con tutti i quattro fondi
    idx = d["SPY"].index
    df, contr, pos, od = P.corri(d, P.VARIANTI[V])
    spy = d["SPY"]["AdjClose"].pct_change()
    df.to_csv(P.RIS / "chiuso_V4_dal_primo_ordine.csv")
    sv = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V4_quattro_fondi_gamba_netta"].dropna()
    cs = B.controllo_sviluppo(sv, spy, "E")
    print("sviluppo (lettura E)", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1), round(cs["giorni_in_guadagno"] * 100, 1), cs["giorni_con_posizione"])
    x = df.loc[P.INIZIO_GIUDIZIO:, "netto"]
    posiz = df["somma_assoluta"] > 0
    m = B.misura(x, spy, PROVA, "V4 (quattro fondi: TLT, GLD, DBC, UUP; gamba netta)", "E", posizione=posiz.reindex(x.index))
    com = sv.index.intersection(x[x.index <= "2024-12-31"].index)
    scarto = float((sv.reindex(com) - x.reindex(com)).abs().max())
    B.salva(m, P.QUI, "Serie rifatta con `prova.corri` (V4): la gamba netta (differenza dallo SPY tenuto al 100%), netta di costi; in pari: gia' oltre i contanti, conto = serie + contanti.",
            f"Controllo: sul 2016-2024 la serie rifatta differisce dalla salvata al massimo di {scarto:.6f} al giorno. Il confronto SPY e' lo SPY tenuto (non la gamba). "
            f"Giorni con posizione = giorni con somma assoluta dei pesi > 0.")


if __name__ == "__main__":
    main()
