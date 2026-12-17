"""Prova 55, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: colonna «1» = V1_B200_sopra_05_comprato_o_fuori
(SPY intero se piu' della meta delle azioni dell'universo e' sopra la media a 200 giorni, altrimenti fuori). Importa prova.py SENZA modificarlo; cambia solo la fine dei dati:
barre giornaliere Alpaca dell'universo esteso (`dati/chiuso_giornalieri_universo_500.csv.gz`, via chiuso_gruppo1) e SPY Yahoo in dati/chiuso_gb_alias/.
L'ampiezza si ricalcola intera (2016-2026) senza toccare risultati/ampiezza.csv. Lancio: python3 -m stock.ricerca.prova_055.chiuso_2025_2026"""
from __future__ import annotations

import shutil

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_gruppo_b as gb

VERSIONE = "V1_B200_sopra_05_comprato_o_fuori"


def main() -> None:
    gb.apri(55)                                   # prima di leggere qualunque dato dal 2025
    cg.attiva()                                   # caricatori comuni estesi (prima di importare prova.py, che li importa per nome)
    from stock.ricerca.prova_055 import prova as p
    p.FINE = g.FIN
    g.alias("SPY.csv", "SPY", "Adj Close")
    shutil.copy(g.ALIAS / "SPY.csv", gb.ALIAS / "SPY.csv")
    p.DATI = gb.ALIAS
    spy_df = p.spy_serie()
    giorni = pd.DatetimeIndex(spy_df.index)
    giorni = giorni[giorni >= "2016-01-04"]
    d = p.vault.taglia(p.giornalieri_universo(500).set_index("ora")).reset_index()
    a = p.ampiezza(d[["simbolo", "ora", "Close"]], p.universo_mensile(500), giorni)
    a_vecchia = pd.read_csv(p.RIS / "ampiezza.csv", index_col=0, parse_dates=True)
    com_a = a_vecchia.index.intersection(a.index)
    scarto_b200 = float((a_vecchia.loc[com_a, "B200"] - a.loc[com_a, "B200"]).abs().max())
    spy_adj = spy_df["Adj Close"].reindex(giorni)
    spy = spy_adj.pct_change().fillna(0.0)
    a = a.reindex(giorni)
    pieno = a[["B200", "B50", "NHL", "A10"]].notna().all(axis=1) & a["B200"].shift(63).notna()
    i_inizio = int(np.flatnonzero(pieno.to_numpy())[0])
    pp = p.posizioni(1, a, spy_adj)
    pp = pp.where(np.arange(len(pp)) >= i_inizio)
    df = p.rendimenti(pp, spy, i_inizio)
    x = df["netto"]
    vecchia = pd.read_csv(p.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["1"].dropna()
    com = vecchia.index.intersection(x.index)
    dif = (vecchia[com] - x[com]).abs()
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    riga = gb.misura(xc, 55, VERSIONE, p.QUI, "C0", spy=spy, pos=df["peso"],
                     nota=f"dati Alpaca (universo esteso, base di aggiustamento nuova) e Yahoo scaricati il 17/12/2026; confronto con la serie salvata sul 2017-2024: {len(com)} giorni, scarto massimo {dif.max():.2e}, "
                          f"giorni con scarto sopra 1e-6: {int((dif > 1e-6).sum())}, correlazione {float(np.corrcoef(vecchia[com], x[com])[0, 1]):.4f}; scarto massimo di B200 sul 2016-2024: {scarto_b200:.3f}; "
                          f"azioni contate a fine periodo: {int(a['N'].dropna().iloc[-1])}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`ampiezza`, `posizioni`, `rendimenti`; solo la variante 1): B200 = quota delle azioni dell'universo mensile (500 piu' scambiate del mese prima, con almeno 252 barre) "
                "che chiudono sopra la media semplice a 200 giorni; p = +1 se B200 > 0,5 altrimenti 0; segnale a chiusura t, ordine a chiusura t+1, peso dal giorno t+2; costi 0,01% per lato + tassa SEC. "
                "Tipo C0: lunga sulla borsa o fuori a zero senza interessi, quindi oltre i contanti = serie - contanti di ogni giorno.")
    print({k: riga[k] for k in ("sharpe_oltre_contanti", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione", "nota")})


if __name__ == "__main__":
    main()
