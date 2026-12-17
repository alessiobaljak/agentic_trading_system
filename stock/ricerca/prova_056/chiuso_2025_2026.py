"""Prova 56, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: colonna «4» = V4_DZ4_sopra_1_fuori
(fuori dallo SPY se la variazione a 4 settimane della z a 156 settimane dell'indice giornaliero dell'incertezza sulla politica economica e' sopra +1, altrimenti 100% SPY).
Importa prova.py e scarica.py SENZA modificarli; cambia solo la fine dei dati: indice FRED USEPUINDXD (curl), VIX e SPY (Yahoo) in dati/chiuso_gb_alias/.
Lancio: python3 -m stock.ricerca.prova_056.chiuso_2025_2026"""
from __future__ import annotations

import shutil

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb

VERSIONE = "V4_DZ4_sopra_1_fuori"


def main() -> None:
    gb.apri(56)                                   # prima di leggere qualunque dato dal 2025 (e prima di importare prova.py: FINE si legge all'importazione)
    from stock.ricerca.prova_056 import prova as p
    from stock.ricerca.prova_056 import scarica as sc
    p.FINE = g.FIN
    g.alias("SPY.csv", "SPY", "Adj Close")
    shutil.copy(g.ALIAS / "SPY.csv", gb.ALIAS / "SPY.csv")
    g.alias("p56_yahoo_VIX.csv", "^VIX", "Adj Close", "2012-12-01")
    shutil.copy(g.ALIAS / "p56_yahoo_VIX.csv", gb.ALIAS / "p56_yahoo_VIX.csv")
    gb.fred_curl("USEPUINDXD", gb.ALIAS / "p56_fred_USEPUINDXD.csv", inizio="2013-01-01", nome_colonna="EPU")
    sc.F_EPU = gb.ALIAS / "p56_fred_USEPUINDXD.csv"
    sc.F_VIX = gb.ALIAS / "p56_yahoo_VIX.csv"
    p.DATI = gb.ALIAS
    spy_df = pd.read_csv(gb.ALIAS / "SPY.csv", index_col=0, parse_dates=True).sort_index()
    spy = spy_df["Adj Close"].pct_change().dropna()
    giorni = pd.DatetimeIndex(spy_df.index)
    epu = sc.epu()
    e5 = p.serie_e5(epu)
    le5 = np.log(e5)
    lv5 = np.log(p.v5_vix(sc.vix()))
    dec = p.giorni_decisione(giorni)
    sig = {d: p.segnali(p.giorno_dati(d), le5, lv5, e5) for d in dec}
    ev = p.eventi(4, dec, sig)
    df = p.rendimenti(ev, spy)
    x = df["netto"]
    vecchia = pd.read_csv(p.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["4"].dropna()
    com = vecchia.index.intersection(x.index)
    dif = (vecchia[com] - x[com]).abs()
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    riga = gb.misura(xc, 56, VERSIONE, p.QUI, "C0", spy=spy, pos=df["peso"],
                     nota=f"dati FRED (curl) e Yahoo scaricati il 17/12/2026; ultimo dato dell'indice {epu.index[-1].date()}; confronto con la serie salvata sul 2016-2024: {len(com)} giorni, "
                          f"scarto massimo {dif.max():.2e}, giorni con scarto sopra 1e-6: {int((dif > 1e-6).sum())}; ordini del venerdi nel periodo: {int((ev.index >= g.INI).sum())}, a peso 0: {int(((ev.index >= g.INI) & (ev == 0)).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`serie_e5`, `v5_vix`, `giorni_decisione`, `segnali`, `eventi`, `rendimenti`; solo la variante 4): E5 = media a 5 giorni di calendario dell'indice dell'incertezza; "
                "z a 156 settimane; DZ4 = z - z di 4 settimane prima; p = 0 se DZ4 > +1, altrimenti +1 sullo SPY; dato fino al giorno prima, ordine alla chiusura del venerdi; costi 0,01% per lato + tassa SEC. "
                "Tipo C0: lunga sulla borsa o fuori a zero senza interessi, quindi oltre i contanti = serie - contanti di ogni giorno.")
    print({k: riga[k] for k in ("sharpe_oltre_contanti", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione", "nota")})


if __name__ == "__main__":
    main()
