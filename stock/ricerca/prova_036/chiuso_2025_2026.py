"""Prova 36, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: V2_maggioranza_9_su_17.
Importa prova.py SENZA modificarlo; cambia solo la fine dei dati (11 dicembre 2026): i file letti da prova.carica() (SPY.csv, p34_yahoo_VIX.csv)
sono sostituiti da copie piu' lunghe in dati/chiuso_g1_alias/ (stesse colonne). Lancio: python3 -m stock.ricerca.prova_036.chiuso_2025_2026"""
from __future__ import annotations

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.prova_036 import prova as p

VERSIONE = "V2_maggioranza_9_su_17"


def main() -> None:
    g.sposta_fine()
    g.alias("SPY.csv", "SPY", "Adj Close")
    g.alias("p34_yahoo_VIX.csv", "^VIX", "Adj Close")
    p.DATI = g.ALIAS
    d = p.carica()
    ret = d["spy"].pct_change()
    pos = p.posizione(p.peso_segnale(p.voti(d), "maggioranza"))
    x = p.simula(pos, ret)
    import pandas as pd
    vecchia = pd.read_csv(p.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE]
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    assert not xc.isna().any()
    riga = g.misura(xc, 36, VERSIONE, p.QUI, "C0", spy=ret,
                    nota=f"dati Yahoo scaricati l'11/12/2026; scarto massimo dalla serie salvata sul 2008-2024: {scarto:.2e}; giorni con peso>0: {int((pos[xc.index] > 0).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`prova.carica`, `voti`, `peso_segnale` tipo maggioranza, `posizione`, `simula`): costi 0,02% per lato + tassa SEC, "
                "17 voti sul premio per la varianza (R da 5 a 21), peso 1 se almeno 9 voti su 17. Dati: SPY e ^VIX da Yahoo (yfinance) fino all'11/12/2026.")
    print(riga)


if __name__ == "__main__":
    main()
