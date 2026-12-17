"""Prova 35, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: «A IBS|QQQ|soglia=0.1|uscita=t+2»
(IBS della seduta sotto 0,10: comprato QQQ all'apertura di t+1, venduto alla chiusura di t+2). Importa prova.py SENZA modificarlo; cambia solo la
fine dei dati: il file yahoo_QQQ.csv letto da dati_comuni.giornalieri_yahoo e' sostituito da una copia piu' lunga in dati/chiuso_g1_alias/.
Lancio: python3 -m stock.ricerca.prova_035.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_035 import prova as p

VERSIONE = "A IBS|QQQ|soglia=0.1|uscita=t+2"


def main() -> None:
    g.sposta_fine()
    g.alias("yahoo_QQQ.csv", "QQQ", "AdjClose", inizio="1999-01-04")
    dc.DATI = g.ALIAS
    px = dc.giornalieri_yahoo(["QQQ"])
    q = px["QQQ"]
    r = p.simula_ibs(q, 0.10, 2)
    x = r["netta"]
    vecchia = pd.read_csv(p.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE].dropna()
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    assert not xc.isna().any()
    n_op = sum(1 for o in r["operazioni"] if q.index[o["entrata"]] >= g.INI)
    riga = g.misura(xc, 35, VERSIONE, p.QUI, "C0", spy=g.spy_rend(),
                    nota=f"dati Yahoo scaricati l'11/12/2026; scarto massimo dalla serie salvata sul 2000-2024: {scarto:.2e}; operazioni con entrata nel 2025-2026: {n_op}; giorni in posizione {int((xc != 0).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`prova.simula_ibs`): IBS = (chiusura - minimo)/(massimo - minimo) della seduta t; se < 0,10 compra QQQ all'apertura di t+1 e vende alla chiusura di t+2; "
                "costo 0,02% per lato (commissione + scarto d'apertura). Dati: QQQ da Yahoo fino all'11/12/2026 (con AdjOpen come in dati_comuni).")
    print(riga)


if __name__ == "__main__":
    main()
