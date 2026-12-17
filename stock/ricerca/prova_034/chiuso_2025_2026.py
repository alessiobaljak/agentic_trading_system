"""Prova 34, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026; ricerca/CHIUSO_TUTTE.md).
Versione fissata: «B premio|R=10|positivo|lungo_o_fuori» (serie_nette · B premio). Importa prova.py e griglia.py SENZA modificarli;
cambia solo la fine dei dati (11 dicembre 2026). Lancio: python3 -m stock.ricerca.prova_034.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.prova_034 import prova as p
from stock.ricerca.prova_034.griglia import griglia

VERSIONE = "B premio|R=10|positivo|lungo_o_fuori"


def main() -> None:
    g.sposta_fine()
    spy = g.yahoo("SPY")["AdjClose"].astype(float)
    d = {"spy": spy}
    for n in ("VIX", "VIX3M"):
        d[n] = g.yahoo("^" + n)["Close"].astype(float).reindex(spy.index)
    v = next(x for x in griglia() if x["nome"] == VERSIONE)
    ret = spy.pct_change()
    cal = pd.Series(spy.index.to_series().diff().dt.days.fillna(1).values, index=spy.index)
    pos = p.posizione(v, p.segnale(v, d))
    x = p.simula(pos, ret, cal)
    # controllo: stessa serie sul 2016-2024 con i dati nuovi, contro la serie salvata dalla prova
    vecchia = pd.read_csv(p.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE]
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    assert not xc.isna().any()
    riga = g.misura(xc, 34, VERSIONE, p.QUI, "C0", spy=ret,
                    nota=f"dati Yahoo scaricati l'11/12/2026 (SPY, VIX); scarto massimo dalla serie salvata sul 2008-2024: {scarto:.2e}; giorni lungo {int((pos[xc.index] > 0).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`prova.segnale`, `prova.posizione`, `prova.simula`, `griglia`): costi 0,01% per lato, tassa SEC, prestito 0,3%, "
                "segnale a chiusura t e ordine a chiusura t+1, come nella prova. Dati: SPY, ^VIX e ^VIX3M scaricati da Yahoo (yfinance) fino all'11/12/2026.")
    print(riga)


if __name__ == "__main__":
    main()
