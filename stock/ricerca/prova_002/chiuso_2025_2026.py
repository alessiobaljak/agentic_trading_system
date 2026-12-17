"""Prova 2, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: «3 T-4 -> 3o giorno, con costi».
Importa prova.py SENZA modificarlo (giri, serie, VARIANTI); cambia solo la cartella dei dati (SPY Yahoo fino all'11/12/2026).
Lancio: python3 -m stock.ricerca.prova_002.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.chiuso_gruppo_c import misura_e_scrivi
from stock.ricerca.prova_002 import prova as p

NOME = "3 T-4 -> 3o giorno"
VERSIONE = NOME + ", con costi"


def main() -> None:
    g.sposta_fine()
    g.alias("SPY.csv", "SPY", "Adj Close", inizio="1993-01-29")
    d = pd.read_csv(g.ALIAS / "SPY.csv", index_col=0, parse_dates=True)
    p.controlla_serie(d, prova=2)
    adj = d["Adj Close"]
    ep, eg = p.VARIANTI[NOME]
    gi = p.giri(adj, ep, eg)
    x, m, gl = p.serie(adj, gi, True)
    old = pd.read_csv(p.DATI / "SPY.csv", index_col=0, parse_dates=True)["Adj Close"]
    go = p.giri(old, ep, eg)
    xo, _, _ = p.serie(old, go, True)
    com = xo.index.intersection(x.index)
    com = com[(com >= pd.Timestamp('2008-01-01')) & (com <= pd.Timestamp('2024-11-30'))]  # la copia Yahoo gia' salvata parte da giugno 2007
    scarto = float((xo[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    mc = m[xc.index]
    nz = sum(1 for a, b, v in gl if b >= g.INI)
    misura_e_scrivi(xc, 2, VERSIONE, p.QUI, "C0",
                    "Codice della prova importato (`prova.giri`, `prova.serie`): SPY comprato 4 giorni prima della fine del mese (T-4) e venduto il 3o giorno del mese dopo, costi 0,01% entrata e 0,02206% uscita. Dati: SPY da Yahoo fino all'11/12/2026.",
                    nota=f"dati Yahoo scaricati l'11/12/2026; scarto massimo dalla serie salvata sul 2008-novembre 2024 (il giro di dicembre 2024 nella serie salvata non c'e': finiva il 31 dicembre): {scarto:.2e}; giri con uscita nel 2025-2026: {nz}")
    print(open(p.QUI / "risultati" / "chiuso_2025_2026.csv").read())


if __name__ == "__main__":
    main()
