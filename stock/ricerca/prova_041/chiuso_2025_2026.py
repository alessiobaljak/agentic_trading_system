"""Prova 41, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: V5_ordine_apertura_w36
(peso della prova 36 V1 «media dei voti», ordine all'apertura di t+2, tratto apertura-apertura). Importa prova.py e la prova 36 SENZA modificarle;
cambia solo la fine dei dati: i file letti (SPY.csv, p34_yahoo_VIX.csv) sono sostituiti da copie piu' lunghe in dati/chiuso_g1_alias/.
Lancio: python3 -m stock.ricerca.prova_041.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.prova_036 import prova as p36
from stock.ricerca.prova_041 import prova as p

VERSIONE = "V5_ordine_apertura_w36"


def main() -> None:
    g.sposta_fine()
    g.alias("SPY.csv", "SPY", "Adj Close")
    g.alias("p34_yahoo_VIX.csv", "^VIX", "Adj Close")
    g.alias("p34_yahoo_VIX3M.csv", "^VIX3M", "Adj Close")
    p36.DATI = g.ALIAS
    p.DATI = g.ALIAS
    d = p36.carica()
    idx = d["spy"].index
    ret = d["spy"].pct_change()
    ret_o = p.aperture_aggiustate(idx).pct_change()
    w36 = p36.peso_segnale(p36.voti(d), "continuo")
    pos = p.pos_apertura(w36)
    x = p36.simula(pos, ret_o)
    vecchia = pd.read_csv(p.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE]
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    assert not xc.isna().any()
    riga = g.misura(xc, 41, VERSIONE, p.QUI, "C0", spy=ret,
                    nota=f"dati Yahoo scaricati l'11/12/2026; scarto massimo dalla serie salvata sul 2008-2024: {scarto:.2e}; SPY di confronto = chiusura-chiusura; giorni con peso>0: {int((pos[xc.index] > 0).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`prova.aperture_aggiustate`, `pos_apertura`, e della 36 `carica`, `voti`, `peso_segnale` continuo, `simula`): "
                "peso deciso alla chiusura di t, vale dall'apertura di t+2, rendimento apertura-apertura aggiustato, costi 0,02% per lato + tassa SEC. Dati: SPY, ^VIX da Yahoo fino all'11/12/2026.")
    print(riga)


if __name__ == "__main__":
    main()
