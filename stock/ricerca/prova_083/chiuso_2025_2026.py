"""Prova 83, periodo chiuso 2025-2026 (17 dicembre 2026). Versione fissata: V3 (QQQ nelle settimane pari dopo la riunione della Fed, contanti nelle dispari).
Importa prova.py SENZA modificarlo: sposta solo la fine dei dati (vault, FINE, Alpaca) all'11 dicembre 2026, aggiunge le 16 riunioni programmate del 2025-2026
(prova_017/date_fomc_2025_2026.csv, fonte federalreserve.gov) a quelle gia' usate e usa i contanti DTB3 estesi (chiuso_g1.contanti).
La serie si rifa dal 2016 e si misura dal 2/1/2025. Lancio: python3 -m stock.ricerca.prova_083.chiuso_2025_2026"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as b
from stock.ricerca import dati_comuni as dc
from stock.ricerca.chiuso_gruppo_c import alias_base, scrivi_md_finale
from stock.ricerca.prova_083 import prova as P

NOME = "V3"
VERSIONE = "V3 (QQQ nelle settimane pari)"


def main() -> None:
    al = alias_base()
    vecchie = pd.read_csv(P.FILE_FOMC)[["annuncio", "tipo"]]
    nuove = pd.read_csv(P.FILE_FOMC.with_name("date_fomc_2025_2026.csv")).rename(columns={"giorno_annuncio": "annuncio"})[["annuncio", "tipo"]]
    pd.concat([vecchie, nuove], ignore_index=True).to_csv(al / "date_fomc_tutte.csv", index=False)
    P.FILE_FOMC = al / "date_fomc_tutte.csv"
    P.FINE = "2026-12-12"
    P.contanti_giornalieri = g.contanti
    cal, f, adj, ret = P.carica()
    a = P.annunci()
    c = P.contanti_giornalieri(cal)
    s = P.sim_variante(NOME, cal, ret, c, a)
    x = s["rend"][s["rend"].index >= P.INIZIO]
    vecchia = pd.read_csv(P.RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(x.index); com = com[com <= "2024-12-31"]
    scarto = float((vecchia[com] - x[com]).abs().max()); corr = float(np.corrcoef(vecchia[com], x[com])[0, 1])
    q = s["q"][s["q"].index >= P.INIZIO]
    posiz = q.abs() > 0
    nota = (f"serie rifatta dal 2016 e misurata dal 2/1/2025; scarto massimo dalla serie salvata sul 2016-2024 {scarto:.2e} (correlazione {corr:.5f}); riunioni programmate usate: {len(a)} "
            f"(di cui {len(nuove)} nel 2025-2026); tipo C1 (interessi dentro: nelle settimane dispari si e' in contanti; tolti i contanti di ogni giorno); giorni con posizione = QQQ in portafoglio")
    riga = b.misura(x, 83, VERSIONE, P.QUI, "C1", spy=g.spy_rend(), nota=nota, pos=posiz)
    scrivi_md_finale(riga, P.QUI, "Codice della prova importato (`prova.carica`, `sim_variante`): settimana k dopo ogni riunione programmata della Fed; QQQ nelle settimane pari, contanti nelle dispari; ordine alla chiusura dell'ultimo giorno di borsa prima della settimana; "
                     "costi e tassa come nella prova. Riunioni 2025-2026 da `prova_017/date_fomc_2025_2026.csv`. Dati: QQQ Alpaca fino all'11/12/2026.")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "giorni_in_guadagno", "giorni_con_posizione", "anno_2025", "anno_2026")})
    print(nota)


if __name__ == "__main__":
    main()
