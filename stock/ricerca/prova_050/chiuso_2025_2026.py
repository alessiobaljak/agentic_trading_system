"""Prova 50, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: B3_VIX9D_sopra_VIX_fuori
(fuori dallo SPY se VIX9D > VIX; segnale a chiusura t, ordine a chiusura t+1, peso dal rendimento t+2). Importa prova.py e scarica.py SENZA modificarli
(carica, segnale, simula_b); cambia solo la fine dei dati: SPY, VIX e VIX9D sono copie piu' lunghe in dati/chiuso_gb_alias/. Non si esegue `esegui()`
(scriverebbe il registro varianti della prova). Lancio: python3 -m stock.ricerca.prova_050.chiuso_2025_2026"""
from __future__ import annotations

import shutil

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb
from stock.ricerca.prova_050 import prova as p
from stock.ricerca.prova_050 import scarica as sc

VERSIONE = "B3_VIX9D_sopra_VIX_fuori"


def main() -> None:
    gb.apri(50)                                   # prima di leggere qualunque dato dal 2025
    g.alias("SPY.csv", "SPY", "Adj Close")
    g.alias("p34_yahoo_VIX.csv", "^VIX", "Adj Close")
    shutil.copy(g.ALIAS / "SPY.csv", gb.ALIAS / "SPY.csv")
    shutil.copy(g.ALIAS / "p34_yahoo_VIX.csv", gb.ALIAS / "p34_yahoo_VIX.csv")
    sc.DATI = gb.ALIAS
    p.DATI = gb.ALIAS
    sc.INDICI = ["VIX9D"]                         # carica() ne usa solo uno per B3
    sc.putcall = lambda: pd.DataFrame({"P/C Ratio": [1.0]}, index=[pd.Timestamp("2024-01-02")])   # non serve a B3
    d = p.carica()
    ret = d["spy"].pct_change(fill_method=None)
    v = next(x for x in p.VARIANTI if x["nome"] == VERSIONE)
    sig = p.segnale(d, v)
    pos = sig.shift(2)
    ok = pos.notna()
    a, b = ok[ok].index[0], ok[ok].index[-1]
    if pos[a:b].isna().any():
        a = pos[a:b][pos[a:b].isna()].index[-1]
        a = pos[a:b].dropna().index[0]
    x = p.simula_b(pos, ret)[a:b]
    vecchia = pd.read_csv(p.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE].dropna()
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    assert not xc.isna().any()
    riga = gb.misura(xc, 50, VERSIONE, p.QUI, "C0", spy=ret, pos=pos,
                     nota=f"dati Cboe (VIX9D) e Yahoo scaricati il 17/12/2026; scarto massimo dalla serie salvata sul 2011-2024: {scarto:.2e}; ultimo giorno con peso: {b.date()}; "
                          f"giorni con peso 1 nel periodo: {int((pos[xc.index] > 0).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`carica`, `segnale`, `simula_b`): peso 1 sullo SPY se VIX9D <= VIX, 0 (fuori) se VIX9D > VIX, deciso alla chiusura di t e valido dal rendimento di t+2; "
                "costi 1,5 punti base per lato + tassa SEC. Tipo C0: da fuori il conto non rende interessi, quindi oltre i contanti = serie - contanti di ogni giorno.")
    print({k: riga[k] for k in ("sharpe_oltre_contanti", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione", "nota")})


if __name__ == "__main__":
    main()
