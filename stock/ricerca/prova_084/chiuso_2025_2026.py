"""Prova 84, periodo chiuso 2025-2026 (17 dicembre 2026). Versione fissata: V5 (IWM, regola «contro»: lungo dopo un'ultima ora debole, corto dopo una forte).
Importa prova.py e dati084.py SENZA modificarli: i minuti del 2025-2026 sono i file `chiuso_p19_min_*.npz` gia' scaricati (stessa fonte e stesso formato dei `p19_min_*.npz`
della prova 19); si preparano in una cartella propria (dati/chiuso_c_alias_084, collegamenti ai file) per far trovare tutto a `carica_minuti`; si sposta solo la fine dei dati
(11 dicembre 2026). Contanti: DTB3 (chiuso_g1.contanti). Seme 7 come nella prova (il controllo a caso non e' usato). Lancio: python3 -m stock.ricerca.prova_084.chiuso_2025_2026"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as b
from stock.ricerca import dati_comuni as dc
from stock.ricerca.chiuso_gruppo_c import scrivi_md_finale
from stock.ricerca.prova_084 import dati084 as D
from stock.ricerca.prova_084 import prova as P

NOME = "V5"
VERSIONE = "V5 (IWM, regola contro)"
AL = dc.DATI / "chiuso_c_alias_084"


def prepara() -> None:
    g.sposta_fine()
    D.FINE = g.FIN
    AL.mkdir(exist_ok=True)
    for f in sorted(dc.DATI.glob("p19_min_*.npz")):
        d = pd.Timestamp(f.stem.split("_")[-1])
        if d <= pd.Timestamp("2024-12-31") and not (AL / f.name).exists():
            os.symlink(f, AL / f.name)
    for f in sorted(dc.DATI.glob("chiuso_p19_min_*.npz")):
        d = pd.Timestamp(f.stem.split("_")[-1])
        if d >= pd.Timestamp("2025-01-01") and d <= g.FIN and not (AL / f"p19_min_{d.date()}.npz").exists():
            os.symlink(f, AL / f"p19_min_{d.date()}.npz")
    dc.DATI = AL


def main() -> None:
    prepara()
    Pm = P.costruisci()
    ds = Pm["calendario"]
    spy_bh = P.spy_tenuto(Pm)
    contanti = g.contanti(ds[1:]).reindex(ds[1:])
    P.P_CAL = ds
    fo, regola = P.VARIANTI[NOME]
    pos = P.posizione(Pm, fo, regola)
    s = P.serie(Pm, fo, pos)
    x = P.serie_esame(s, contanti, "netto")            # notti in posizione: netto; altrove i contanti (come nella prova)
    # controllo contro la serie salvata sul 2016-2024
    vecchia = pd.read_csv(P.RIS / "serie_giornaliere_passate_all_esame.csv", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(x.index); com = com[com <= "2024-12-31"]
    scarto = float((vecchia[com] - x[com]).abs().max())
    posiz = (s["pos"] != 0)
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    n_pos = int(posiz[(posiz.index >= g.INI) & (posiz.index <= g.FIN)].sum())
    nota = (f"serie rifatta dal 2016 e misurata dal 2/1/2025; scarto massimo dalla serie salvata sul 2016-2024 {scarto:.2e}; notti in posizione nel 2025-2026: {n_pos} "
            f"(soglia «misurabile» della prova: 200 notti in 9 anni); tipo C1 (fuori dalle notti scelte la serie e' i contanti; oltre i contanti = serie - contanti)")
    riga = b.misura(xc, 84, VERSIONE, P.QUI, "C1", spy=g.spy_rend(), nota=nota, pos=posiz)
    scrivi_md_finale(riga, P.QUI, "Codice della prova importato (`prova.costruisci`, `posizione`, `serie`, `serie_esame`): IWM tenuto una notte (dalla chiusura all'apertura dopo) lungo se l'ultima ora della seduta e' debole, corto se forte "
                     "(soglia 0,5 U); costi 0,02206% a notte e prestito 1% sul corto. Minuti: file p19 della prova 19 + i `chiuso_p19_min_*` del 2025-2026.")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "giorni_in_guadagno", "giorni_con_posizione", "anno_2025", "anno_2026")})
    print(nota)


if __name__ == "__main__":
    main()
