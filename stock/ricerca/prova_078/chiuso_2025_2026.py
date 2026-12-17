"""Prova 78, periodo chiuso 2025-2026 (17 dicembre 2026). Versione fissata: V4_tutte_spy. Importa prova.py, eventi.py e il codice della 67 SENZA modificarli:
sposta solo la fine dei dati (vault, FINE_E, Alpaca, SPY, tassi) all'11 dicembre 2026. Le pagine Wikipedia salvate il 15-16 dicembre 2026 contengono gia' i cambi del 2025-2026.
Si rifa l'intera serie dal 2016 (le posizioni dipendono dal passato) e si misura solo dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_078.chiuso_2025_2026"""
from __future__ import annotations

import shutil

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo_b as b
from stock.ricerca import chiuso_gruppo1 as cg1
from stock.ricerca import dati_comuni as dc
from stock.ricerca.chiuso_gruppo_c import scrivi_md_finale
from stock.ricerca.prova_067 import eventi as V67
from stock.ricerca.prova_067 import prova as P67
from stock.ricerca.prova_078 import eventi as V
from stock.ricerca.prova_078 import prova as P

NUM = 4
VERSIONE = "V4_tutte_spy"
AL = dc.DATI / "chiuso_c_alias"


def prepara_dati() -> None:
    g.sposta_fine()
    AL.mkdir(exist_ok=True)
    d = g.yahoo("SPY").rename(columns={"AdjClose": "Adj Close"})[["Adj Close", "Close", "High", "Low", "Open", "Volume"]]
    d.index.name = "Date"
    d.to_csv(AL / "SPY.csv")
    shutil.copy(dc.DATI / "p64_elenco.csv", AL / "p64_elenco.csv")
    t = g.tassi().rename("DTB3")           # DTB3 gia' scaricato (FRED con curl): storico + periodo chiuso
    t.index.name = "Date"
    t.to_csv(AL / "p61_fred_DTB3.csv")
    # le due «prove» importano barre_alpaca e DATI per nome: si spostano nei loro moduli
    V67.DATI = AL; P67.DATI = AL
    V67.barre_alpaca = cg1.barre_alpaca_est
    V.barre_alpaca = cg1.barre_alpaca_est
    V67.FINE_E = g.FIN
    V.FINE_E = g.FIN


def main() -> None:
    prepara_dati()
    cal, hedge, ev, i0 = P.preparazione()
    dtb3 = P67.tasso("DTB3", cal)
    n = len(cal)
    ten, info = P.piano(NUM, ev, n, hedge, i0)
    sim, extra = P.simula(ten, cal, dtb3)
    x = sim["netto"]
    # controllo di riproducibilita' sul 2016-2024 contro la serie salvata
    vecchia = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)[f"V{NUM}"].dropna()
    com = vecchia.index.intersection(x.index)
    com = com[com <= "2024-12-31"]
    scarto = float((vecchia[com] - x[com]).abs().max()); corr = float(np.corrcoef(vecchia[com], x[com])[0, 1])
    pos = (sim["posizioni"] > 0) | (sim["lordo"] != 0)
    nuovi = [q for q in ten if q["E"] >= pd.Timestamp("2025-01-01")]
    nota = (f"serie rifatta dal 2016 e misurata dal 2/1/2025; scarto massimo dalla serie salvata sul 2016-2024 {scarto:.2e} (correlazione {corr:.5f}); eventi tenuti con E nel 2025-2026: {len(nuovi)}; "
            f"eventi tenuti in tutto {len(ten)}; tipo C1 (interessi dentro, tolti i contanti di ogni giorno)")
    riga = b.misura(x, 78, VERSIONE, P.QUI, "C1", spy=g.spy_rend(), nota=nota, pos=pos)
    scrivi_md_finale(riga, P.QUI, "Codice della prova importato (`prova.preparazione`, `piano`, `simula`) e della 67 (`eventi`, `prova`), 5% per gamba, massimo 20 gambe, corto coperto con SPY per beta, riacquisto alla chiusura di E-1; "
                     "costi, scarto di prezzo (0,02% titoli, 0,01% ETF) e prestito (3% / 5%) come nella prova. Eventi dalle pagine Wikipedia (400, 600, 500) salvate il 15-16 dicembre 2026; prezzi Alpaca fino all'11/12/2026.")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "giorni_in_guadagno", "giorni_con_posizione", "anno_2025", "anno_2026")})
    print(nota)


if __name__ == "__main__":
    main()
