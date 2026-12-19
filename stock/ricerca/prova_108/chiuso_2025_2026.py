"""Prova 108, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026; versione fissata il 19 dicembre in ricerca/CHIUSO_TUTTE.md).
Versione fissata: V6 (SPY se lo SPY sta sopra la media a 200 giorni, contanti sotto, senza leva), tipo C0 (contanti dentro, tolti ogni giorno).
Importa prova.py SENZA modificarlo (DATI, stato_acceso, pesi_da_stato, PESI, posizioni, rendimenti, corsa/serie_conto, apertura/chiusura come in carica()): cambia solo
la fine dei dati (copia Yahoo dello SPY fino all'11/12/2026 in dati/chiuso_g1_alias/) e i contanti (chiuso_g1.contanti). Per la V6 servono solo i prezzi dello SPY: gli altri
tre fondi (SSO, SPXL, IEF) hanno peso zero e prezzo costante (rendimento 0), non si leggono. Serie rifatta dal 4/1/2016, misurata dal 2/1/2025.
Lancio: python3 -m stock.ricerca.prova_108.chiuso_2025_2026"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb
from stock.ricerca import vault

NOME = "V6"
VERSIONE = "V6 (SPY sopra la media a 200 giorni, contanti sotto, senza leva)"
MOTIVO = "decisione del proprietario del 17 dicembre, versione V6 fissata il 19 dicembre in CHIUSO_TUTTE.md"


def main() -> None:
    if not vault.aperta(108):
        vault.segna_apertura(108, MOTIVO)             # prima di leggere qualunque dato dal 2025
    assert vault.aperta(108)
    g.sposta_fine()
    gb.ALIAS.mkdir(exist_ok=True)
    from stock.ricerca.prova_108 import prova as P
    g.alias("SPY.csv", "SPY", "Adj Close")
    P.DATI = g.ALIAS
    spy = pd.read_csv(P.DATI / "SPY.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(spy, prova=108)
    spy = vault.taglia(spy)
    cal = spy.index
    cl = pd.DataFrame(1.0, index=cal, columns=P.ATTIVI)
    ap = pd.DataFrame(1.0, index=cal, columns=P.ATTIVI)
    cl["SPY"], ap["SPY"] = spy["Adj Close"], spy["Open"] * spy["Adj Close"] / spy["Close"]
    assert not cl["SPY"].isna().any() and not ap["SPY"].isna().any(), "SPY con giorni mancanti"
    adj = cl["SPY"].to_numpy(float)
    ac = P.stato_acceso(adj)
    tg = P.pesi_da_stato(ac, *P.PESI[NOME])
    pos_all = P.posizioni(tg)
    rn, ri = P.rendimenti(cl, ap)
    c_np = g.contanti(cal).to_numpy(float)
    j0 = int(np.flatnonzero(cal >= P.INIZIO)[0])
    idx = cal[j0:]
    assert not np.isnan(P.media_200(adj)[j0 - 1]), "media a 200 giorni non disponibile al 31/12/2015"
    xv, costo, ordini = P.corsa(pos_all, rn, ri, c_np, j0, len(cal))
    x = pd.Series(xv, index=idx)
    vecchia = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(x.index)
    dif = (vecchia[com] - x[com]).abs()
    posiz = pd.Series(pos_all[j0:, 0] != 0, index=idx)
    nota = (f"dati Yahoo (SPY) fino all'11/12/2026; confronto con la serie salvata sul 2016-2024: {len(com)} giorni, scarto massimo {dif.max():.2e}, giorni con scarto sopra 1e-6: {int((dif > 1e-6).sum())}; "
            f"cambi di posizione nel 2025-2026: {int(pd.Series(ordini, index=idx)[idx >= g.INI].sum())}; tipo C0 (contanti dentro, tolti ogni giorno)")
    riga = gb.misura(x, 108, VERSIONE, P.QUI, "C0", spy=g.spy_rend(), nota=nota, pos=posiz)
    g.scrivi_md(riga, P.QUI, "Codice della prova importato (`stato_acceso`, `pesi_da_stato`, `PESI`, `posizioni`, `rendimenti`, `corsa`/`serie_conto`, variante V6): alla chiusura di t lo SPY (Adj Close) sopra la media semplice "
                "delle ultime 200 chiusure = ACCESO, altrimenti contanti; ordine all'apertura del giorno dopo; commissione 0,05% + scarto 0,01% sullo SPY per gamba; contanti DTB3 sulla parte non investita. "
                "Giorni con posizione = giorni con lo SPY in portafoglio.")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "giorni_in_guadagno", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione")})
    print(nota)


if __name__ == "__main__":
    main()
