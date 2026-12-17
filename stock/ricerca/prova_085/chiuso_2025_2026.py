"""Prova 85, periodo chiuso 2025-2026 (17 dicembre 2026). Versione fissata: V1 (SPY lungo dall'ultimo giorno del mese al 15, contanti il resto).
Importa prova.py SENZA modificarlo: sposta solo la fine dei dati (vault, SPY Yahoo fino all'11/12/2026 in dati/chiuso_c_alias) e i contanti (chiuso_g1.contanti).
Il calendario della prova esige un mese con un giorno >= 15: l'ultimo mese (dicembre 2026, dati all'11) non ce l'ha e non ha finestra completa
(«solo finestre complete»): la serie si ferma al 30 novembre 2026. La serie si rifa dall'inizio (giugno 2007) e si misura dal 2/1/2025.
Lancio: python3 -m stock.ricerca.prova_085.chiuso_2025_2026"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as b
from stock.ricerca.chiuso_gruppo_c import alias_base, scrivi_md_finale
from stock.ricerca.prova_085 import prova as P

NOME = "V1"
VERSIONE = "V1 (prima meta' del mese)"


def main() -> None:
    al = alias_base()
    P.DATI = al
    P.contanti_giornalieri = g.contanti
    cal, r = P.carica()
    cal = cal[cal <= pd.Timestamp("2026-11-30")]            # dicembre 2026 non ha ancora un giorno >= 15
    r = r.reindex(cal)
    c = P.contanti_giornalieri(cal)
    fin = P.finestre(NOME, cal)
    pos = P.posizione(fin, len(cal))
    s = P.simula(pos, r, c)
    x = s["x"]
    vecchia = pd.read_csv(P.RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(x.index); com = com[(com >= "2007-08-01") & (com <= "2024-12-31")]
    scarto = float((vecchia[com] - x[com]).abs().max())
    posiz = pd.Series(pos[1:] != 0, index=x.index)
    n_fin = sum(1 for a, bb, sg in fin if cal[bb] >= g.INI)
    nota = (f"serie rifatta dal 2007 e misurata dal 2/1/2025 al 30/11/2026 (dicembre 2026 senza finestra completa); scarto massimo dalla serie salvata sul 2007-2024 {scarto:.2e} (la copia Yahoo parte da giugno 2007, la salvata dal 1993); "
            f"finestre con fine nel 2025-2026: {n_fin}; tipo C1 (interessi dentro: fuori dalla finestra si e' in contanti; tolti i contanti di ogni giorno)")
    riga = b.misura(x, 85, VERSIONE, P.QUI, "C1", spy=g.spy_rend(), nota=nota, pos=posiz)
    scrivi_md_finale(riga, P.QUI, "Codice della prova importato (`prova.carica`, `finestre`, `posizione`, `simula`): SPY comprato alla chiusura dell'ultimo giorno del mese e venduto alla chiusura del primo giorno con data >= 15; "
                     "costi 0,01% per lato (+ tassa SEC sul venduto), contanti DTB3 il resto del tempo. Dati: SPY Yahoo fino all'11/12/2026.")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "giorni_in_guadagno", "giorni_con_posizione", "anno_2025", "anno_2026")})
    print(nota)


if __name__ == "__main__":
    main()
