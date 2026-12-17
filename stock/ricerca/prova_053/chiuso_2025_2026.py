"""Prova 53, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: colonna «8» = V8_conto_tesoro_zT4_sopra_1_fuori
(p = 0 se la z a 156 settimane della variazione a 4 settimane del conto del Tesoro e' sopra +1, altrimenti +1 sullo SPY). Importa prova.py e scarica.py SENZA
modificarli; cambia solo la fine dei dati (FRED riscaricato con curl, SPY Yahoo) in dati/chiuso_gb_alias/.
Lancio: python3 -m stock.ricerca.prova_053.chiuso_2025_2026"""
from __future__ import annotations

import shutil

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb

VERSIONE = "V8_conto_tesoro_zT4_sopra_1_fuori"


def main() -> None:
    gb.apri(53)                                   # prima di leggere qualunque dato dal 2025 (e prima di importare prova.py: FINE si legge all'importazione)
    from stock.ricerca.prova_053 import prova as p
    from stock.ricerca.prova_053 import scarica as sc
    p.FINE = g.FIN
    g.alias("SPY.csv", "SPY", "Adj Close")
    shutil.copy(g.ALIAS / "SPY.csv", gb.ALIAS / "SPY.csv")
    for s in sc.SERIE:
        gb.fred_curl(s, gb.ALIAS / f"p53_fred_{s}.csv")
    sc.DATI = gb.ALIAS
    p.DATI = gb.ALIAS
    spy_df = pd.read_csv(gb.ALIAS / "SPY.csv", index_col=0, parse_dates=True).sort_index()
    spy = spy_df["Adj Close"].pct_change().dropna()
    giorni = pd.DatetimeIndex(spy_df.index)
    tab = p.tabella()
    ev, cal = p.eventi(8, tab, giorni)
    df = p.rendimenti(ev, spy)
    x = df["netto"]
    vecchia = pd.read_csv(p.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["8"].dropna()
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    riga = gb.misura(xc, 53, VERSIONE, p.QUI, "C0", spy=spy, pos=df["peso"],
                     nota=f"dati FRED (curl) e Yahoo scaricati il 17/12/2026; scarto massimo dalla serie salvata sul 2016-2024: {scarto:.2e}; ordini del giovedi nel 2025-2026: {int((cal['ordine'] >= g.INI).sum())}; "
                          f"ordini a peso 0: {int(((cal['ordine'] >= g.INI) & (cal['peso'] == 0)).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`tabella`, `eventi`, `rendimenti`; solo la variante 8): liquidita' netta della Fed = WALCL - conto del Tesoro - fondi parcheggiati; z a 156 settimane "
                "della variazione a 4 settimane del conto del Tesoro (zT4); fuori dallo SPY se zT4 > +1, altrimenti 100% SPY; dato del mercoledi noto il giovedi 16:30, ordine alla chiusura del giorno dopo; costi 1,5 punti base + tassa SEC. "
                "Tipo C0: lunga sulla borsa o fuori a zero senza interessi, quindi oltre i contanti = serie - contanti di ogni giorno.")
    print({k: riga[k] for k in ("sharpe_oltre_contanti", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione", "nota")})


if __name__ == "__main__":
    main()
