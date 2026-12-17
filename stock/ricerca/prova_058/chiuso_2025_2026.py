"""Prova 58, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: V1_SVXY_calma (25% del conto in SVXY quando VIX/VIX3M < 0,90,
altrimenti contanti). Importa prova.py e scarica.py SENZA modificarli (carica, pannello, segnali, simula); cambia solo la fine dei dati: SPY, VIX, VIX3M, UVXY, SVXY
(Yahoo, storico intero riscaricato) in dati/chiuso_gb_alias/. Non si esegue `controllo()` (riscriverebbe risultati/controllo_dati.md): il controllo dei salti si fa qui.
Lancio: python3 -m stock.ricerca.prova_058.chiuso_2025_2026"""
from __future__ import annotations

import shutil

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb

VERSIONE = "V1_SVXY_calma"


def main() -> None:
    gb.apri(58)                                   # prima di leggere qualunque dato dal 2025 (e prima di importare prova.py: FINE si legge all'importazione)
    from stock.ricerca.prova_058 import prova as p
    from stock.ricerca.prova_058 import scarica as sc
    p.FINE = g.FIN
    for nome, sim, adj, ini in (("SPY.csv", "SPY", "Adj Close", "2007-06-01"), ("p34_yahoo_VIX.csv", "^VIX", "Adj Close", "2007-06-01"),
                                ("p34_yahoo_VIX3M.csv", "^VIX3M", "Adj Close", "2007-06-01"), ("p58_yahoo_UVXY.csv", "UVXY", "Adj Close", "2011-01-01"),
                                ("p58_yahoo_SVXY.csv", "SVXY", "Adj Close", "2011-01-01")):
        g.alias(nome, sim, adj, ini)
        shutil.copy(g.ALIAS / nome, gb.ALIAS / nome)
    p.DATI = gb.ALIAS
    sc.DATI = gb.ALIAS
    d = p.carica()
    # controllo dei salti (come in prova.controllo, senza scrivere nulla): variazioni oltre il 60% in un giorno, fuori dal 5-6 febbraio 2018
    salti = {}
    for s in ("UVXY", "SVXY"):
        r = d[s]["Close"].pct_change()
        salti[s] = [str(t.date()) for t, v in r.items() if abs(v) > 0.60 and str(t.date()) not in ("2018-02-05", "2018-02-06")]
    pan = p.pannello(d)
    sg = p.segnali(pan)
    df = p.simula(1, pan, sg)
    df = df[(df.index >= p.INIZIO_ESAME) & (df.index <= g.FIN)]
    x = df["netto"]
    vecchia = pd.read_csv(p.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)[VERSIONE].dropna()
    com = vecchia.index.intersection(x.index)
    dif = (vecchia[com] - x[com]).abs()
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    spy = pan["SPY"].pct_change()
    riga = gb.misura(xc, 58, VERSIONE, p.QUI, "C0", spy=spy, pos=(df["peso"] > 0).astype(float),
                     nota=f"dati Yahoo scaricati il 17/12/2026 (storico intero); confronto con la serie salvata sul 2016-2024: {len(com)} giorni, scarto massimo {dif.max():.2e}, "
                          f"giorni con scarto sopra 1e-6: {int((dif > 1e-6).sum())}; salti oltre il 60% fuori dal 5-6/2/2018: {salti}; "
                          f"peso medio nel periodo {float(df['peso'][xc.index].mean()):.3f}; costo medio {float(df['costo'][xc.index].mean() * 1e4):.2f} punti base al giorno")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`carica`, `pannello`, `segnali`, `simula`; solo la variante 1): S = VIX/VIX3M; con S < 0,90 si compra SVXY per il 25% del conto (ordine alla chiusura del giorno dopo il segnale), "
                "si tiene finche' il segnale resta, altrimenti contanti; costi 0,05% per lato + tassa SEC. SVXY e' un fondo quotato sulla volatilita' (dal 2018 a 0,5x): "
                "la serie e' sul conto con il resto a zero (nessun interesse), quindi tipo C0: oltre i contanti = serie - contanti di ogni giorno.")
    print({k: riga[k] for k in ("sharpe_oltre_contanti", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione", "nota")})


if __name__ == "__main__":
    main()
