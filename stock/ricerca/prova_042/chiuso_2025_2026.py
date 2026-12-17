"""Prova 42, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: V1_media_M50
(media fra il peso della prova 36 V1 e il voto del credito HYG/IEF sopra la media di 50 giorni). Importa prova.py e la 36 SENZA modificarle;
cambia solo la fine dei dati: i file letti (SPY.csv, p34_yahoo_VIX.csv, p28_yahoo_IEF.csv, p42_yahoo_HYG.csv) sono sostituiti da copie piu' lunghe
in dati/chiuso_g1_alias/. Lancio: python3 -m stock.ricerca.prova_042.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.prova_036 import prova as p36
from stock.ricerca.prova_042 import prova as p
from stock.ricerca.prova_042 import scarica as sc

VERSIONE = "V1_media_M50"


def main() -> None:
    g.sposta_fine()
    g.alias("SPY.csv", "SPY", "Adj Close")
    g.alias("p34_yahoo_VIX.csv", "^VIX", "Adj Close")
    g.alias("p34_yahoo_VIX3M.csv", "^VIX3M", "Adj Close")
    g.alias("p28_yahoo_IEF.csv", "IEF", "AdjClose")
    g.alias("p42_yahoo_HYG.csv", "HYG", "AdjClose")
    p36.DATI = g.ALIAS
    p.DATI = g.ALIAS
    sc.FILE = g.ALIAS / "p42_yahoo_HYG.csv"
    d = p36.carica()
    idx = d["spy"].index
    ret = d["spy"].pct_change()
    w36 = p36.peso_segnale(p36.voti(d), "continuo")
    vc = p.voto_credito(idx, 50)
    pos = p36.posizione(p.segnale(w36, vc, "media"))
    x = p36.simula(pos, ret)
    vecchia = pd.read_csv(p.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE]
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    assert not xc.isna().any()
    riga = g.misura(xc, 42, VERSIONE, p.QUI, "C0", spy=ret,
                    nota=f"dati Yahoo scaricati l'11/12/2026; scarto massimo dalla serie salvata sul 2008-2024: {scarto:.2e}; giorni con peso>0: {int((pos[xc.index] > 0).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`prova.voto_credito` M=50, `segnale` tipo media, e della 36 `carica`, `voti`, `peso_segnale`, `posizione`, `simula`): "
                "costi 0,02% per lato + tassa SEC. Dati: SPY, ^VIX, IEF, HYG da Yahoo fino all'11/12/2026.")
    print(riga)


if __name__ == "__main__":
    main()
