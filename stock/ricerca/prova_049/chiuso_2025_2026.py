"""Prova 49, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: colonna «7» di rendimenti_giornalieri
(fondi con leva sui titoli di Stato, contro la folla, p = clip(-z/2), applicato allo SPY). Importa prova.py e scarica.py SENZA modificarli;
cambia solo la fine dei dati: SPY.csv e i rapporti CFTC sono copie piu' lunghe in dati/chiuso_gb_alias/.
Lancio: python3 -m stock.ricerca.prova_049.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as gb
from stock.ricerca.prova_049 import prova as p
from stock.ricerca.prova_049 import scarica as sc

VERSIONE = "7"


def main() -> None:
    gb.apri(49)                                   # prima di leggere qualunque dato dal 2025
    g.alias("SPY.csv", "SPY", "Adj Close")
    import shutil
    shutil.copy(g.ALIAS / "SPY.csv", gb.ALIAS / "SPY.csv")
    sc.DATI = gb.ALIAS                            # i rapporti CFTC si riscaricano (stessa API) fino all'11/12/2026 nella cartella alias
    p.DATI = gb.ALIAS
    ris = p.esegui_tutto()
    x = ris["serie"][7]["netto"]
    w = ris["pesi"][7]
    vecchia = pd.read_csv(p.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["7"].dropna()
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    riga = gb.misura(xc, 49, VERSIONE, p.QUI, "C0", spy=ris["spy"], pos=ris["serie"][7]["peso"],
                     nota=f"dati CFTC e Yahoo scaricati l'17/12/2026; scarto massimo dalla serie salvata sul 2013-2024: {scarto:.2e}; ordini del lunedi nel 2025-2026: {int((w.index >= g.INI).sum())}; "
                          f"peso medio {float(ris['serie'][7]['peso'][xc.index].mean()):.3f}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`esegui_tutto`, tutte le 8 varianti ricalcolate come nella prova per il solo inizio comune; si misura la 7): "
                "fondi con leva sui titoli di Stato (somma delle 5 scadenze), z a 156 settimane note, p = clip(-z/2, -1, 1) sullo SPY, ordine all'asta di chiusura del lunedi, costi 1,5 punti base + tassa SEC. "
                "Tipo C0: la parte non investita rende 0 e il corto non ha interessi, quindi oltre i contanti = serie - contanti di ogni giorno (anche i giorni a peso zero).")
    print({k: riga[k] for k in ("sharpe_oltre_contanti", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026", "giorni_con_posizione", "nota")})


if __name__ == "__main__":
    main()
