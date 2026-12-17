"""Prova 59, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: colonna «2» = V2_rientro_solo_grandi_mosse
(come V1, cioe' contro l'eccesso di giorno dei 6 fondi per paese EWJ, EWY, EWT, EWH, EWA, EWS, coperti con lo SPY, solo se |rendimento dello SPY del giorno| >= 1%;
posizione dalla chiusura di t all'apertura di t+1). Importa prova.py e scarica.py SENZA modificarli (carica, segnali, simula); cambia solo la fine dei dati:
SPY e i 6 fondi (Yahoo, storico intero riscaricato) in dati/chiuso_gb_alias/. Non si esegue `principale()` ne' `controllo_dati()` (riscriverebbero risultati/).
Lancio: python3 -m stock.ricerca.prova_059.chiuso_2025_2026"""
from __future__ import annotations

import shutil

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb

VERSIONE = "V2_rientro_solo_grandi_mosse"


def main() -> None:
    gb.apri(59)                                   # prima di leggere qualunque dato dal 2025
    from stock.ricerca.prova_059 import prova as p
    from stock.ricerca.prova_059 import scarica as sc
    g.alias("SPY.csv", "SPY", "Adj Close")
    shutil.copy(g.ALIAS / "SPY.csv", gb.ALIAS / "SPY.csv")
    for s in sc.FONDI:
        g.alias(f"p59_yahoo_{s}.csv", s, "AdjClose", "2016-01-04")
        shutil.copy(g.ALIAS / f"p59_yahoo_{s}.csv", gb.ALIAS / f"p59_yahoo_{s}.csv")
    sc.DATI = gb.ALIAS
    p.DATI = gb.ALIAS
    d = p.carica()
    spy_ret = d["SPY"]["AdjClose"].pct_change().dropna()
    S = pd.DataFrame({s: d[s]["Close"] / d[s]["Open"] - 1 for s in p.FONDI})
    m = d["SPY"]["Close"] / d["SPY"]["Open"] - 1
    beta, e, z = p.segnali(S, m)
    nt = p.notte(d)
    idx_cal = d["SPY"].index
    primo = z.dropna(how="all").index[0]
    nt = nt.loc[primo:]
    df, pe = p.simula(2, beta, z, m, nt, idx_cal)
    x = df["netto"]
    vecchia = pd.read_csv(p.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["2"].dropna()
    com = vecchia.index.intersection(x.index)
    dif = (vecchia[com] - x[com]).abs()
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    riga = gb.misura(xc, 59, VERSIONE, p.QUI, "E", spy=spy_ret, pos=(df["peso_fondi"] > 0).astype(float),
                     nota=f"dati Yahoo scaricati il 17/12/2026 (storico intero dal 2016); confronto con la serie salvata sul 2016-2024: {len(com)} giorni, scarto massimo {dif.max():.2e}, "
                          f"giorni con scarto sopra 1e-6: {int((dif > 1e-6).sum())}; notti con posizione nel periodo: {int((df['peso_fondi'][xc.index] > 0).sum())}; "
                          f"costo medio {float(df['costo'][xc.index].mean() * 1e4):.2f} punti base al giorno; ultima notte {x.index[-1].date()}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`carica`, `segnali`, `simula`; solo la variante 2): z = eccesso di giorno (apertura-chiusura) di ciascun fondo rispetto al beta sullo SPY, "
                "su 60 sedute precedenti; p_i = -clip(z_i,-2,2)/12 se |rendimento SPY apertura-chiusura| >= 1%; copertura con lo SPY; posizione solo la notte (chiusura t -> apertura t+1); "
                "costi 0,05% per lato sui fondi, 0,01% sullo SPY, tassa SEC e prestito 0,3% l'anno sul venduto. Tipo E: lunga e corta coperta con lo SPY e solo notturna "
                "(il resto del conto e' nei contanti), quindi oltre i contanti = serie; conto = serie + contanti.")
    print({k: riga[k] for k in ("sharpe_oltre_contanti", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione", "sharpe_lettura_alt", "nota")})


if __name__ == "__main__":
    main()
