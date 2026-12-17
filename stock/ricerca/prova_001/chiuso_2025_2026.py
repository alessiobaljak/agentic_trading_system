"""Prova 1, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: «2 QQQ, con costi» (la notte su QQQ).
Importa prova.py SENZA modificarlo (carica, COSTO); cambia solo la cartella dei dati (copia Yahoo fino all'11/12/2026 in dati/chiuso_g1_alias/).
Lancio: python3 -m stock.ricerca.prova_001.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.chiuso_gruppo_c import misura_e_scrivi
from stock.ricerca.prova_001 import prova as p

VERSIONE = "2 QQQ, con costi"


def main() -> None:
    g.sposta_fine()
    g.alias("QQQ.csv", "QQQ", "Adj Close", inizio="1999-03-10")
    p.DATI = g.ALIAS
    q = p.carica("QQQ")
    x = q["notte"].dropna() - p.COSTO
    old = pd.read_csv(p.QUI.parent / "dati" / "QQQ.csv", index_col=0, parse_dates=True)
    vecchia = (old["Open"] * old["Adj Close"] / old["Close"] / old["Adj Close"].shift(1) - 1).dropna() - p.COSTO
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    assert not xc.isna().any()
    riga = misura_e_scrivi(xc, 1, VERSIONE, p.QUI, "C0", "Codice della prova importato (`prova.carica`, `prova.COSTO`): guadagno della notte = apertura aggiustata(t) / chiusura aggiustata(t-1) - 1, meno 0,02206% a notte. Dati: QQQ da Yahoo fino all'11/12/2026.",
                    nota=f"dati Yahoo scaricati l'11/12/2026; scarto massimo dalla serie salvata sul 1999-2024: {scarto:.2e}; ogni giorno una notte in posizione ({len(xc)})")
    print(riga)


if __name__ == "__main__":
    main()
