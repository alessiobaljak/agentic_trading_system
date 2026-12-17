"""Prova 82, periodo chiuso 2025-2026 (17 dicembre 2026). Versione fissata: V4 (orizzonte 42 giorni: SPY tenuto per la quota dei 6 settori con rendimento a 42 giorni positivo).
Importa prova.py e scarica.py SENZA modificarli: sposta solo la fine dei dati (vault, secondo estremo di Yahoo) all'11 dicembre 2026 e la cartella dei file
(dati/chiuso_c_alias: i 9 fondi settoriali scaricati di nuovo con la stessa fonte, Yahoo con curl «Mozilla/5.0»; SPY e DTB3 dall'alias comune).
La serie si rifa dall'inizio e si misura dal 2/1/2025. Lancio: python3 -m stock.ricerca.prova_082.chiuso_2025_2026"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as b
from stock.ricerca.chiuso_gruppo_c import alias_base, scrivi_md_finale
from stock.ricerca.prova_082 import prova as P
from stock.ricerca.prova_082 import scarica as S

QUI0 = Path(__file__).parent
NOME = "V4"
VERSIONE = "V4 (orizzonte 42 giorni)"


def main() -> None:
    al = alias_base()
    (al / "dati").mkdir(exist_ok=True)
    (al / "dati" / "SPY.csv").write_bytes((al / "SPY.csv").read_bytes())      # P.carica legge QUI.parent/dati/SPY.csv
    S.D = al / "p82"
    S.URL = S.URL.replace("period2=1735689600", "period2=" + str(int(pd.Timestamp("2026-12-12", tz="UTC").timestamp())))
    S.principale()
    P.DATI = al / "p82"
    P.QUI = al / "x"
    P.contanti_giornalieri = g.contanti
    cal, spy, adj = P.carica()
    c = P.contanti_giornalieri(cal)
    quote = {n: P.quote_variante(n, adj) for n in P.VARIANTI}
    fm = P.fine_mese(cal)
    prima = min(i for i in fm if all(np.isfinite(q.iloc[i]) for q in quote.values()))
    s = P.simula(cal, spy, c, quote[NOME], inizio_i=prima)
    x = s["rend"]
    vecchia = pd.read_csv(P.RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(x.index); com = com[com <= "2024-12-31"]
    scarto = float((vecchia[com] - x[com]).abs().max()); corr = float(np.corrcoef(vecchia[com], x[com])[0, 1])
    posiz = s["q"].abs() > 0
    nota = (f"serie rifatta dal 2016 e misurata dal 2/1/2025; scarto massimo dalla serie salvata sul 2016-2024 {scarto:.2e} (correlazione {corr:.5f}); cambi di quota con ordine nel 2025-2026: "
            f"{sum(1 for d in s['cambi'] if d >= g.INI)}; tipo C1 (interessi dentro: la quota non investita rende i contanti; tolti i contanti di ogni giorno); giorni con posizione = quota di SPY diversa da zero")
    riga = b.misura(x, 82, VERSIONE, QUI0, "C1", spy=g.spy_rend(), nota=nota, pos=posiz)
    scrivi_md_finale(riga, QUI0, "Codice della prova importato (`prova.carica`, `quote_variante`, `simula`): all'ultimo giorno di borsa del mese la quota di SPY e' la quota dei 6 settori (energia, banche, immobili, trasporti, dettaglio, metalli) "
                     "con rendimento a 42 giorni di borsa positivo; ordine all'apertura del giorno dopo; costi e prestito come nella prova; la parte non investita rende i contanti. Dati dei fondi scaricati di nuovo con Yahoo fino all'11/12/2026.")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "giorni_in_guadagno", "giorni_con_posizione", "anno_2025", "anno_2026")})
    print(nota)


if __name__ == "__main__":
    main()
