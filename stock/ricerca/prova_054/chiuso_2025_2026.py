"""Prova 54, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: colonna «1» = V1_R_sopra_0_comprato_o_fuori
(lunedi: SPY dall'apertura alla chiusura se il Bitcoin ha reso di piu' di zero fra venerdi e domenica, altrimenti fuori). Importa prova.py e scarica.py SENZA
modificarli; cambia solo la fine dei dati: Bitcoin (Yahoo «Mozilla/5.0») e SPY sono copie piu' lunghe in dati/chiuso_gb_alias/.
Lancio: python3 -m stock.ricerca.prova_054.chiuso_2025_2026"""
from __future__ import annotations

import shutil

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb

VERSIONE = "V1_R_sopra_0_comprato_o_fuori"


def main() -> None:
    gb.apri(54)                                   # prima di leggere qualunque dato dal 2025 (e prima di importare prova.py: FINE si legge all'importazione)
    from stock.ricerca.prova_054 import prova as p
    from stock.ricerca.prova_054 import scarica as sc
    p.FINE = g.FIN
    g.alias("SPY.csv", "SPY", "Adj Close")
    shutil.copy(g.ALIAS / "SPY.csv", gb.ALIAS / "SPY.csv")
    sc.FILE = gb.ALIAS / "p54_btc_usd.csv"
    sc.URL = sc.URL.replace("period2=1735689600", "period2=1797033600")      # fino all'11 dicembre 2026 compreso
    p.DATI = gb.ALIAS
    spy_df = p.prezzi_spy()
    spy = spy_df["Adj Close"].pct_change().dropna()
    btc = p.leggi_btc()
    sig = p.segnali(btc)
    df, pe = p.serie_variante(1, sig, spy_df)
    x = df["netto"]
    vecchia = pd.read_csv(p.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["1"].dropna()
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    riga = gb.misura(xc, 54, VERSIONE, p.QUI, "E", spy=spy, pos=df["peso"],
                     nota=f"dati Yahoo (Bitcoin e SPY) scaricati il 17/12/2026, ultimo Bitcoin {btc.index[-1].date()}; scarto massimo dalla serie salvata sul 2016-2024: {scarto:.2e}; "
                          f"lunedi con peso 1 nel periodo: {int((df['peso'][xc.index] > 0).sum())}; ordini del lunedi: {int((pe.index >= g.INI).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`segnali`, `serie_variante`; solo la variante 1): R = rendimento del Bitcoin da venerdi a domenica (chiusure 00:00 UTC); "
                "se R > 0 il lunedi si compra lo SPY all'apertura e si vende alla chiusura dello stesso giorno, altrimenti si sta fuori; costi 0,01% per lato + tassa SEC. "
                "Tipo E (letto cosi' perche' la strategia e' in posizione solo da apertura a chiusura del lunedi, senza posizioni la notte: il resto del conto sta nei contanti, quindi "
                "oltre i contanti = serie; conto = serie + contanti). `prova_076/universo.csv` dice C0 per questa prova: la lettura C0 e' scritta accanto nel csv (colonne *_lettura_alt).")
    print({k: riga[k] for k in ("sharpe_oltre_contanti", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione", "sharpe_lettura_alt", "nota")})


if __name__ == "__main__":
    main()
