"""Prova 28, periodo chiuso 2025-2026: versione fissata «G miscele classi | inverso_volatilita_63 | SPY, TLT, GLD».
Riusa senza modificarlo il motore (motore.py) e la griglia; i prezzi Yahoo (stessa fonte, «Mozilla/5.0») sono riscaricati fino all'11 dicembre 2026
tramite `chiuso_gruppo1.giornalieri_yahoo_est` al posto di `scarica()`. Il conto gira intero e si tiene dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_028.chiuso_2025_2026"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(28)   # PRIMA di ogni lettura di dati del 2025
cg.attiva()
from stock.ricerca.prova_028 import griglia as gr, motore as mo, prova as p28, scarica as sc  # noqa: E402

NOME = "G miscele classi|inverso_volatilita_63|classi=SPY,TLT,GLD"


def scarica_est(s: str) -> pd.DataFrame:
    return cg.giornalieri_yahoo_est([s], inizio="1996-01-01")[s].drop(columns=["AdjOpen"], errors="ignore")


def main():
    sc.scarica = scarica_est   # motore.Pannello.da_dati fa `from ...scarica import scarica` a ogni chiamata
    P = mo.Pannello.da_dati()
    v = [x for x in gr.griglia() if x["nome"] == NOME]
    assert len(v) == 1
    r = mo.variante(P, v[0])
    netta = p28.serie_di(r, P.date, "netta")
    vecchia = pd.read_csv(p28.QUI / "risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(netta.index)
    dif = (netta.reindex(com) - vecchia.reindex(com)).abs()
    ctl = (f"controllo sul 1996-2024: {len(com)} giorni in comune, scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {int((dif > 1e-6).sum())}, "
           f"Sharpe salvata {cm.sharpe(vecchia):.3f} / rifatta {cm.sharpe(netta.reindex(com)):.3f}")
    print(ctl)
    netta.to_csv(p28.QUI / "risultati/chiuso_serie_inverso_volatilita_63_completa.csv", header=["netto"])
    serie = netta[netta.index >= cm.INIZIO]
    m = cm.misura(serie, cm.spy_tenuto(), 28, "G miscele classi · inverso_volatilita_63 · SPY,TLT,GLD", tipo="E", alt=True)
    m["costo_bp_giorno"] = float(np.nanmean(np.asarray(r["costi"])[-len(serie):]) * 1e4)
    cm.salva(m, p28.QUI)
    come = (f"Motore della prova 28 senza modifiche, prezzi Yahoo dei 21 simboli riscaricati dal 1996 all'11 dicembre 2026 (`chiuso_gruppo1.giornalieri_yahoo_est`). {ctl}. "
            f"Costo medio nel periodo chiuso {m['costo_bp_giorno']:.2f} punti base al giorno. Tipo E (come in `prova_076/universo.csv`): conto = serie + contanti.")
    cm.scrivi_md(m, p28.QUI, come)


if __name__ == "__main__":
    main()
