"""Prova 43, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: V5_SOXL_SOXS_mensile
(corto di SOXL e di SOXS a pesi uguali, ribilancio mensile). Importa prova.py e scarica.py SENZA modificarli; cambia solo la fine dei dati:
i file letti (SPY.csv, p43_yahoo_SOXL.csv, p43_yahoo_SOXS.csv) sono sostituiti da copie piu' lunghe in dati/chiuso_g1_alias/.
La simulazione parte dal primo giorno comune come nella prova (capitale 1) e prosegue fino all'11/12/2026.
Lancio: python3 -m stock.ricerca.prova_043.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.prova_043 import prova as p
from stock.ricerca.prova_043 import scarica as sc

VERSIONE = "V5_SOXL_SOXS_mensile"


def main() -> None:
    g.sposta_fine()
    g.alias("SPY.csv", "SPY", "Adj Close")
    for s in ("SOXL", "SOXS"):
        g.alias(f"p43_yahoo_{s}.csv", s, "AdjClose")
    p.DATI = g.ALIAS
    sc.DATI = g.ALIAS
    v = next(x for x in p.VARIANTI if x["nome"] == VERSIONE)
    ra, rb = p.carica_coppia(v["coppia"])
    rib = p.giorni_ribilancio(ra.index, v["ribilancio"])
    x, info = p.simula(ra, rb, rib)
    vecchia = pd.read_csv(p.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE].dropna()
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    assert not xc.isna().any()
    ret = g.spy_rend()
    riga = g.misura(xc, 43, VERSIONE, p.QUI, "E", spy=ret,
                    nota=f"dati Yahoo scaricati l'11/12/2026; scarto massimo dalla serie salvata sul periodo vecchio: {scarto:.2e}; ribilanci totali {info['ribilanci']}; capitale sempre positivo: {info['equity_ok']}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`prova.carica_coppia`, `giorni_ribilancio`, `simula`): corto di SOXL e SOXS a pesi uguali, ribilancio all'ultimo giorno di borsa del mese, "
                "commissione 0,05% + tassa SEC, prestito 5% l'anno. Serie di tipo E (come in ELENCO_PROVE.md): oltre i contanti = la serie, sul conto = serie + contanti. Dati: SOXL, SOXS, SPY da Yahoo fino all'11/12/2026.")
    print(riga)


if __name__ == "__main__":
    main()
