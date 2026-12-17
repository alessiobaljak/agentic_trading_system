"""Prova 22, periodo chiuso 2025-2026: versione fissata «RIACQUISTI | tenuta 63 | quota 0,1 | copertura pari».
Riusa senza modificarli segnali22.py, prova.py (Fabbrica, simula_variante), griglia.py e prova_018/fabbrica.py; cambia solo la fine dei dati (11 dicembre 2026):
prezzi Alpaca estesi e documenti SEC (fatti 10-K/10-Q depositati fino all'11 dicembre 2026) riscaricati in `dati/chiuso_p22_sec/` da `chiuso_scarica_sec.py`.
Il conto gira intero dal 2016 e si tiene dal 2 gennaio 2025. Lancio: python3 -m stock.ricerca.prova_022.chiuso_2025_2026"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(22)   # PRIMA di ogni lettura di dati del 2025
cg.attiva()
from stock.ricerca.prova_018 import fabbrica as fb  # noqa: E402
from stock.ricerca.prova_022 import prova as p22, segnali22 as s22  # noqa: E402
from stock.ricerca.prova_022.griglia import griglia  # noqa: E402

NOME = "RIACQUISTI||tenuta=63|quota=0.1|copertura=pari"
s22.SEC = s22.SEC.parent / "chiuso_p22_sec"


def main():
    v = [x for x in griglia() if x["nome"] == NOME]
    assert len(v) == 1
    v = v[0]
    pann = fb.Pannello.da_dati()
    dati = s22.carica(pann)
    fab = p22.Fabbrica(pann, dati)
    r, info = p22.simula_variante(fab.segnale(v), v, pann)
    netta = r["netta"]
    vecchia = pd.read_csv(p22.QUI / "risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(netta.index)
    dif = (netta.reindex(com) - vecchia.reindex(com)).abs()
    ctl = (f"controllo sul 2016-2024: {len(com)} giorni in comune, scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {int((dif > 1e-6).sum())}, "
           f"correlazione {np.corrcoef(netta.reindex(com), vecchia.reindex(com))[0, 1]:.4f}, Sharpe salvata {cm.sharpe(vecchia):.3f} / rifatta {cm.sharpe(netta.reindex(com)):.3f}")
    print(ctl)
    netta.to_csv(p22.QUI / "risultati/chiuso_serie_RIACQUISTI_63_completa.csv", header=["netto"])
    serie = netta[netta.index >= cm.INIZIO]
    m = cm.misura(serie, cm.spy_tenuto(), 22, "serie_nette · RIACQUISTI||tenuta=63|quota=0.1|copertura=pari", tipo="E")
    m["costo_bp_giorno"] = float(r["costi"][r["costi"].index >= cm.INIZIO].mean() * 1e4)
    m["giorni_con_posizione_tot"] = info["giorni_con_posizione"]
    cm.salva(m, p22.QUI)
    cop = float((pann.ammessi & np.isfinite(fab.riac())).sum() / pann.ammessi.sum())
    come = (f"Riacquisti degli ultimi 4 trimestri / capitalizzazione, 10% piu' alto comprato e 10% piu' basso venduto, tenuta 63 giorni, 500 azioni piu' scambiate del mese prima. "
            f"Fatti SEC (companyfacts, primo deposito) riscaricati fino all'11 dicembre 2026. Quota di azioni-giorno ammesse con segnale: {cop*100:.1f}%. "
            f"{ctl}. Costo medio nel periodo chiuso {m['costo_bp_giorno']:.2f} punti base al giorno. Tipo E (lunghi e corti in pari): conto = serie + contanti.")
    cm.scrivi_md(m, p22.QUI, come)


if __name__ == "__main__":
    main()
