"""Prova 19, periodo chiuso 2025-2026: versione fissata «VWAP | singolo | soglia 0,75 | uscita al rientro | contro | LIMITE».
Riusa senza modificarli scarica.py, pannello.py, segnali.py, motore.py e prova.py: cambiano solo la fine dei dati (11 dicembre 2026), l'inizio dello
scarico (1 novembre 2024: servono 20 sedute prima del 2 gennaio 2025 per le medie) e i nomi dei file (chiuso_p19_*), per non toccare quelli vecchi.
Le barre di novembre-dicembre 2024 sono riscaricate con lo stesso aggiustamento delle nuove. Ogni giorno e' indipendente (niente notte): la serie e' tagliata dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_019.chiuso_2025_2026"""
import sys

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(19)   # PRIMA di ogni lettura di dati del 2025
cg.attiva()
from stock.ricerca import dati_comuni as dc  # noqa: E402
from stock.ricerca.prova_019 import scarica as sc, pannello as pn, motore as mt, segnali as sg, prova as p19  # noqa: E402
from stock.ricerca.prova_019.griglia import griglia  # noqa: E402

NOME = "VWAP|forma=singolo|soglia=0.75|uscita=rientro|verso=contro|LIMITE"
sc.INIZIO, sc.FINE = "2024-11-01", "2026-12-11"
sc.file_giorno = lambda g: dc.DATI / f"chiuso_p19_min_{pd.Timestamp(g).date()}.npz"
pn.FILE = dc.DATI / "chiuso_p19_pannello.npz"


def main():
    if "--scarica" in sys.argv:
        sys.argv = sys.argv[:1]   # scarica.main() legge sys.argv[1] come «mese di prova»: nessuno
        sc.main()
        return
    v = [x for x in griglia() if x["nome"] == NOME]
    assert len(v) == 1
    v = v[0]
    P = pn.carica()
    pc = sg.piano(P, v)
    op = p19.esegui_piano(P, pc, v["esecuzione"] == "limite")
    s = mt.serie(P, op, pc["peso"])
    idx = np.flatnonzero(P.Nu > 0)
    x_tutta = pd.Series(s[idx], index=P.date[idx])
    vecchia = pd.read_csv(p19.QUI / "risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)[NOME].dropna()
    vecchia = vecchia[vecchia.index >= "2024-12-01"]
    com = vecchia.index.intersection(x_tutta.index)
    dif = (x_tutta.reindex(com) - vecchia.reindex(com)).abs()
    ctl = (f"controllo su dicembre 2024 (barre riscaricate contro quelle del 2016-2024): {len(com)} giorni in comune, scarto massimo {dif.max():.2e}, "
           f"somma rifatta {x_tutta.reindex(com).sum():.5f} / salvata {vecchia.reindex(com).sum():.5f}")
    print(ctl)
    x = x_tutta[x_tutta.index >= cm.INIZIO]
    ese = op["eseguita"]
    r_chiuso = P.date[P.day[op["r"]]] >= cm.INIZIO
    n_op = int((ese & r_chiuso).sum())
    ris = p19.QUI / "risultati"
    x.to_csv(ris / "chiuso_serie_VWAP_075_rientro_limite.csv", header=["netto"])
    m = cm.misura(x, cm.spy_tenuto(), 19, "serie_nette · VWAP|singolo|soglia 0,75|rientro|contro|LIMITE", tipo="E")
    m["operazioni"] = n_op
    m["giorni_con_strumenti"] = int(len(x))
    cm.salva(m, p19.QUI)
    come = (f"Piano e motore della prova 19 senza modifiche; barre al minuto Alpaca «all» (seduta 09:30-15:59) di SPY, QQQ, IWM e delle 30 azioni piu' scambiate del mese, dal 1 novembre 2024 all'11 dicembre 2026 "
            f"(`dati/chiuso_p19_min_*.npz`), pannello `dati/chiuso_p19_pannello.npz`. Operazioni eseguite nel periodo chiuso: {n_op} (ordini limite non eseguiti: {int((~ese & r_chiuso).sum())}). "
            f"Serie giornaliera: somma dei rendimenti netti delle operazioni del giorno (peso del piano) nei giorni con strumenti operativi; giorni senza operazioni valgono 0. "
            f"Tipo E (aperta e chiusa nello stesso giorno): conto = serie + contanti, come in `prova_076/universo.csv`.")
    cm.scrivi_md(m, p19.QUI, come)


if __name__ == "__main__":
    main()
