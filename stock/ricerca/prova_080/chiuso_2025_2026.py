"""Prova 80, periodo chiuso 2025-2026 (17 dicembre 2026). Versione fissata: V2_solo_lunghi (rapporti CFTC dei commerciali, finestra 156 settimane, soglie 80/20, solo lunghi).
Importa prova.py e scarica.py SENZA modificarli: sposta solo la fine dei dati (vault, ULTIMO, PERIOD2 di Yahoo) all'11 dicembre 2026 e la cartella dei file scaricati
(dati/chiuso_c_alias_080: CFTC e fondi scaricati di nuovo con le stesse fonti: publicreporting.cftc.gov e Yahoo «Mozilla/5.0»). Contanti: DTB3 (chiuso_g1.contanti).
La serie si rifa dall'inizio (il segnale usa 156 settimane di storia) e si misura dal 2/1/2025.
Lancio: python3 -m stock.ricerca.prova_080.chiuso_2025_2026"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import dati_comuni as dc
from stock.ricerca import chiuso_gruppo_b as b
from stock.ricerca.chiuso_gruppo_c import scrivi_md_finale
from stock.ricerca.prova_080 import prova as P
from stock.ricerca.prova_080 import scarica as S

NUM = 2
VERSIONE = "V2_solo_lunghi"
AL = dc.DATI / "chiuso_c_alias_080"


def main() -> None:
    g.sposta_fine()
    AL.mkdir(exist_ok=True)
    S.DATI = AL
    S.PERIOD2 = int(pd.Timestamp("2026-12-12").timestamp())
    P.ULTIMO = "2026-12-11"
    P.contanti_giornalieri = g.contanti
    S.controlla_nomi()
    d = P.carica()
    df, contr, costo, pos = P.corri(d, P.VARIANTI[NUM])
    x = df["netto"]
    vecchia = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)[P.VARIANTI[NUM]["nome"]].dropna()
    com = vecchia.index.intersection(x.index); com = com[com <= "2024-12-30"]
    scarto = float((vecchia[com] - x[com]).abs().max()); corr = float(np.corrcoef(vecchia[com], x[com])[0, 1])
    posiz = (pos.abs().sum(axis=1).shift(1).fillna(0.0) > 0) | (pos.abs().sum(axis=1) > 0)
    ultimo_cftc = max(S.cftc(m)["data"].max() for m in P.MERCATI)
    nota = (f"serie rifatta dall'inizio e misurata dal 2/1/2025; scarto massimo dalla serie salvata sul 2005-2024: {scarto:.2e} (correlazione {corr:.5f}); ultimo rapporto CFTC {ultimo_cftc.date()}; "
            f"tipo C1 (interessi dentro: la parte liquida rende DTB3; tolti i contanti di ogni giorno); giorni con posizione = quota diversa da zero (apertura o chiusura del giorno)")
    riga = b.misura(x, 80, VERSIONE, P.QUI, "C1", spy=g.spy_rend(), nota=nota, pos=posiz)
    scrivi_md_finale(riga, P.QUI, "Codice della prova importato (`prova.carica`, `corri`): rapporti CFTC dei commerciali (lunghi meno corti su interesse aperto) di oro, argento, petrolio, rame; indice percentile a 156 settimane; lungo se >= 80, uscita fra 40 e 60; "
                     "fondi GLD, SLV, USO, CPER; ordine all'apertura del primo giorno di borsa dopo il venerdi'; costi e prestito come nella prova. Dati scaricati di nuovo con le stesse fonti fino all'11/12/2026.")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "giorni_in_guadagno", "giorni_con_posizione", "anno_2025", "anno_2026")})
    print(nota)


if __name__ == "__main__":
    main()
