"""Prova 45, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: «mensile|finestra A|forma 1»
(ultimo giorno del mese, SPY contro IEF, finestra (-3,0), forma 1 = solo SPY). Importa prova.py e motore.py SENZA modificarli; cambia solo la
fine dei dati: SPY.csv e p28_yahoo_IEF.csv sono sostituiti da copie piu' lunghe in dati/chiuso_g1_alias/ (anche le copie p45_* che prova.carica()
scrive finiscono li, non nei dati della prova). Lancio: python3 -m stock.ricerca.prova_045.chiuso_2025_2026"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.prova_045 import motore as mo
from stock.ricerca.prova_045 import prova as p

VERSIONE = "mensile|finestra A|forma 1"


def main() -> None:
    g.sposta_fine()
    g.alias("SPY.csv", "SPY", "Adj Close")
    g.alias("p28_yahoo_IEF.csv", "IEF", "AdjClose")
    p.DATI = g.ALIAS
    date, spy, ief = p.carica()
    r_spy = np.r_[0.0, spy[1:] / spy[:-1] - 1]
    r_ief = np.r_[0.0, ief[1:] / ief[:-1] - 1]
    sel = date >= mo.INIZIO_OPERAZIONI
    idx = date[sel]
    ev = mo.eventi(date, spy, ief, "mensile")
    r = mo.valuta(date, r_spy, r_ief, ev, "A", 1)
    x = pd.Series(r["netta"][sel], index=idx)
    vecchia = pd.read_csv(p.QUI / "risultati" / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE].dropna()
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    n_ev = sum(1 for e in r["eventi"] if pd.Timestamp(e["uscita"]) >= g.INI)
    riga = g.misura(xc, 45, VERSIONE, p.QUI, "E", spy=g.spy_rend(),
                    nota=f"dati Yahoo scaricati l'11/12/2026; scarto massimo dalla serie salvata sul 2003-2024: {scarto:.2e}; eventi con uscita nel 2025-2026: {n_ev}; giorni con posizione: {int((xc != 0).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`prova.carica`, `motore.eventi`, `motore.valuta`): ogni ultimo giorno di borsa del mese, se SPY ha reso piu' di IEF "
                "dal mese prima (fino al giorno -4) si vende SPY nella finestra (-3,0), altrimenti si compra; costi 0,02% per lato + tassa SEC, prestito 0,3%. "
                "Serie di tipo E (come in ELENCO_PROVE.md): oltre i contanti = la serie, sul conto = serie + contanti. Dati: SPY, IEF da Yahoo fino all'11/12/2026. "
                "Dicembre 2026 non e' finito e non e' un evento (regola del motore).")
    print(riga)


if __name__ == "__main__":
    main()
