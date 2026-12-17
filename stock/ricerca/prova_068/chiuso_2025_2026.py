"""Prova 68, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo V4 (QQQ, soglia 2,0%, quota 1, nell'ultima mezz'ora),
stesso codice di prova.py (importato, non modificato). Cambia solo la fine dei dati: minuti di QQQ da Alpaca (stessi blocchi di 3 mesi di scarica.py,
seduta 09:30-15:59) dal 1/1/2025 all'11/12/2026, aggiunti ai minuti gia' presenti; DFF dal file p6c.
Lancio: python3 -m stock.ricerca.prova_068.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_068 import prova as P
from stock.ricerca.prova_068 import scarica as SC

PROVA = 68
SIMB, SOGLIA, QUOTA, FILTRO = P.VARIANTI["V4"]
FILE_NUOVO = DATI / "chiuso_p68_QQQ_seduta.csv.gz"


def blocchi_nuovi():
    for a in (2025, 2026):
        for m in (1, 4, 7, 10):
            ini = pd.Timestamp(a, m, 1)
            fin = min(ini + pd.DateOffset(months=3), pd.Timestamp("2026-12-12"))
            if ini < fin:
                yield ini.strftime("%Y-%m-%d"), fin.strftime("%Y-%m-%d")


def scarica_minuti() -> None:
    if FILE_NUOVO.exists():
        return
    pezzi = []
    for ini, fin in blocchi_nuovi():
        d = dc.barre_alpaca("QQQ", "1Min", ini, fin)
        if len(d):
            mi = d.index.hour * 60 + d.index.minute
            pezzi.append(d[(mi >= 9 * 60 + 30) & (mi <= 15 * 60 + 59)][["Open", "Close", "Volume"]])
        print(ini, fin, len(d), flush=True)
    nuovo = pd.concat(pezzi)
    nuovo = nuovo[~nuovo.index.duplicated()].sort_index()
    vecchio = pd.read_csv(SC.FILE["QQQ"], index_col=0)
    vecchio.index = pd.to_datetime(vecchio.index, utc=True).tz_convert("America/New_York")
    tutto = pd.concat([vecchio, nuovo[nuovo.index > vecchio.index.max()]])
    tutto = tutto[~tutto.index.duplicated()].sort_index()
    tutto.to_csv(FILE_NUOVO)


def main() -> None:
    A.apri(PROVA)
    scarica_minuti()
    SC.FILE["QQQ"] = FILE_NUOVO
    P.carica_dff = lambda: pd.read_csv(DATI / "p6c_fred_DFF.csv", index_col=0, parse_dates=True)["DFF"].loc[:A.FINE]
    m = P.leggi_minuti(SIMB)
    t = P.tabella(m)
    dff = P.carica_dff()
    lato = P.segnale(t, SOGLIA, FILTRO)
    df = P.serie(t, lato, QUOTA, dff)
    df.to_csv(P.RIS / "chiuso_V4_2016_2026.csv")
    spy = pd.read_csv(DATI / "chiuso_yahoo_SPY.csv", index_col=0, parse_dates=True)["AdjClose"].pct_change()
    sv = pd.read_csv(P.RIS / "rendimenti_giornalieri_netti.csv", index_col=0, parse_dates=True)["V4"].dropna()
    cs = B.controllo_sviluppo(sv, spy, "E")
    print("sviluppo (lettura E)", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1), round(cs["giorni_in_guadagno"] * 100, 1), cs["giorni_con_posizione"])
    x = df["netto"]
    pos = df["lato"] != 0
    mm = B.misura(x, spy, PROVA, "V4 (QQQ, soglia 2,0%, ultima mezz'ora)", "E", posizione=pos)
    com = sv.index.intersection(x[x.index <= "2024-12-31"].index)
    scarto = float((sv.reindex(com) - x.reindex(com)).abs().max())
    B.salva(mm, P.QUI, "Serie rifatta con `prova.tabella`, `prova.segnale` e `prova.serie` (V4); serie in giornata: gia' oltre i contanti, conto = serie + contanti; netto di costi.",
            f"Controllo: sul 2016-2024 la serie rifatta differisce dalla salvata al massimo di {scarto:.6f} al giorno. Giorni con posizione = giorni con operazione (lato diverso da zero).")


if __name__ == "__main__":
    main()
