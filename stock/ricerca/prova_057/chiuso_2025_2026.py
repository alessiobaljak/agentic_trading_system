"""Prova 57, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: colonna «4» = V4_QQQ_tutte_le_riaperture
(a ogni riapertura della borsa: corto su QQQ se il Bitcoin ha reso di piu' di zero nelle ultime 24 ore, lungo se meno; dall'apertura alla chiusura). Importa prova.py
e la prova 54 SENZA modificarle; cambia solo la fine dei dati: Bitcoin e QQQ (Yahoo «Mozilla/5.0») in dati/chiuso_gb_alias/.
Lancio: python3 -m stock.ricerca.prova_057.chiuso_2025_2026"""
from __future__ import annotations

import shutil

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb

VERSIONE = "V4_QQQ_tutte_le_riaperture"


def main() -> None:
    gb.apri(57)                                   # prima di leggere qualunque dato dal 2025 (e prima di importare prova.py: FINE si legge all'importazione)
    from stock.ricerca.prova_054 import prova as p54
    from stock.ricerca.prova_054 import scarica as sc54
    from stock.ricerca.prova_057 import prova as p
    p.FINE = g.FIN
    p54.FINE = g.FIN
    g.alias("QQQ.csv", "QQQ", "Adj Close")
    shutil.copy(g.ALIAS / "QQQ.csv", gb.ALIAS / "QQQ.csv")
    sc54.FILE = gb.ALIAS / "p54_btc_usd.csv"
    sc54.URL = sc54.URL.replace("period2=1735689600", "period2=1797033600")      # fino all'11 dicembre 2026 compreso
    p.DATI = gb.ALIAS
    qqq_px = p.prezzi("QQQ")
    btc = p.P54.leggi_btc()
    ev_q = p.riaperture(qqq_px.index, btc)
    df, ordini = p.serie_variante(4, ev_q, qqq_px)
    x = df["netto"]
    vecchia = pd.read_csv(p.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["4"].dropna()
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    riga = gb.misura(xc, 57, VERSIONE, p.QUI, "E", pos=df["peso"],
                     nota=f"dati Yahoo (Bitcoin e QQQ) scaricati il 17/12/2026, ultimo Bitcoin {btc.index[-1].date()}; scarto massimo dalla serie salvata sul 2016-2024: {scarto:.2e}; "
                          f"riaperture con ordine nel periodo: {int((ordini.index >= g.INI).sum())}, corti {int((ordini[ordini.index >= g.INI] < 0).sum())}, lunghe {int((ordini[ordini.index >= g.INI] > 0).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`riaperture`, `prezzi`, `serie_variante`; solo la variante 4): a ogni riapertura della borsa (lunedi e dopo le feste) RD = rendimento del Bitcoin "
                "nelle ultime 24 ore (chiusure 00:00 UTC); RD > 0 -> corto su QQQ, RD < 0 -> lungo, dall'apertura alla chiusura dello stesso giorno; costi 0,01% per lato + tassa SEC. "
                "Tipo E (letto cosi' perche' le posizioni vivono solo dall'apertura alla chiusura, mai la notte: il resto del conto e' nei contanti, quindi oltre i contanti = serie; "
                "conto = serie + contanti). `prova_076/universo.csv` dice C0: la lettura C0 e' scritta accanto nel csv (colonne *_lettura_alt). SPY tenuto = quello della tabella comune (Yahoo, chiusura aggiustata).")
    print({k: riga[k] for k in ("sharpe_oltre_contanti", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione", "sharpe_lettura_alt", "nota")})


if __name__ == "__main__":
    main()
