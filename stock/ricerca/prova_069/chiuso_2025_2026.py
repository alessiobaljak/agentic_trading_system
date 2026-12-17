"""Prova 69, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo V1 (put vendute su TQQQ e SOXL nei giorni rossi, simulazione
Black-Scholes), stesso codice di prova.py (importato, non modificato). Cambia solo la fine dei dati: barre Alpaca di TQQQ e SOXL («split» e «raw») fino
all'11/12/2026, VXN di Cboe (cdn-api.cboe.com, stesso indirizzo di scarica.py) riscaricato intero, DTB3 con i tassi fino all'11/12/2026.
Le opzioni sono simulate (non prezzi veri), come nella prova. La serie parte dal primo giorno (2016) e si misura dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_069.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_069 import prova as P
from stock.ricerca.prova_069 import scarica as SC

PROVA = 69
NOME = "V1"


def giornalieri(simbolo: str, tipo: str) -> pd.DataFrame:
    d = dc.barre_alpaca(simbolo, "1Day", "2015-01-01", "2026-12-12", tipo)
    d = d.copy()
    d.index = d.index.tz_localize(None).normalize()
    vault.controlla_serie(d, prova=PROVA)
    return d[["Open", "High", "Low", "Close", "Volume"]]


def main() -> None:
    A.apri(PROVA)
    SC.FILE_VXN = DATI / "chiuso_p69_cboe_VXN.csv"
    SC.giornalieri = giornalieri
    P.contanti_giornalieri = A.contanti
    M = P.mercato_reale()
    titoli, leap, lettura, modo = P.VARIANTI[NOME]
    sim = P.simula(M, titoli, leap, lettura, modo)
    sim["rend"].to_csv(P.RIS / "chiuso_V1_2016_2026.csv")
    c = A.contanti(M.date)
    spy = pd.read_csv(DATI / "chiuso_yahoo_SPY.csv", index_col=0, parse_dates=True)["AdjClose"].pct_change()
    sv = pd.read_csv(P.RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True)[NOME].dropna()
    cs = B.controllo_sviluppo(sv, spy, "C")
    print("sviluppo (lettura C)", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1), round(cs["giorni_in_guadagno"] * 100, 1), cs["giorni_con_posizione"])
    x = sim["rend"]
    pos = sim["in_pos"]
    m = B.misura(x, spy, PROVA, "V1 (put su TQQQ e SOXL nei giorni rossi, Black-Scholes)", "C", posizione=pos)
    com = sv.index.intersection(x[x.index <= "2024-12-31"].index)
    scarto = float((sv.reindex(com) - x.reindex(com)).abs().max())
    ops25 = [o for o in sim["ops"] if o["ingresso"] >= pd.Timestamp("2025-01-02")]
    B.salva(m, P.QUI, "Serie rifatta con `prova.mercato_reale` e `prova.simula` (V1); opzioni simulate con Black-Scholes e volatilita' da VXN (TQQQ) e dalla volatilita' a 20 giorni (SOXL); conto con i contanti dentro la serie.",
            f"Operazioni con ingresso dal 2/1/2025: {len(ops25)}. Controllo: sul 2016-2024 la serie rifatta differisce dalla salvata al massimo di {scarto:.6f} al giorno. "
            f"Lettura sul 2016-2024 con la stessa funzione: Sharpe {cs['sharpe_oltre_contanti']:.2f}, annuo {cs['annuo_conto']*100:.1f}%, discesa {cs['discesa_max']*100:.1f}%. Giorni con posizione = giorni con almeno una put aperta (in_pos). Opzioni non reali.")


if __name__ == "__main__":
    main()
