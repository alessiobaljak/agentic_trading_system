"""Prova 26, periodo chiuso 2025-2026: versione fissata «VENERDI | tenuta 63 | lato corto | contro SPY».
Riusa senza modificarli segnali26.py, prova.py (simula_eventi), griglia.py, prova_022/segnali22.py e prova_018/fabbrica.py; cambia solo la fine dei dati
(11 dicembre 2026): prezzi Alpaca estesi e 8-K con voce 2.02 fino all'11 dicembre 2026 (`dati/chiuso_p22_sec/`, scaricati con scarica_sec.py di prova_022).
Il conto gira intero dal 2016 e si tiene dal 2 gennaio 2025. Lancio: python3 -m stock.ricerca.prova_026.chiuso_2025_2026"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(26)   # PRIMA di ogni lettura di dati del 2025
cg.attiva()
from stock.ricerca.prova_018 import fabbrica as fb  # noqa: E402
from stock.ricerca.prova_022 import segnali22 as s22  # noqa: E402
from stock.ricerca.prova_026 import prova as p26, segnali26 as sg  # noqa: E402
from stock.ricerca.prova_026.griglia import griglia  # noqa: E402

NOME = "VENERDI|tenuta=63|lato=corto|contro=spy"
s22.SEC = s22.SEC.parent / "chiuso_p22_sec"


def main():
    v = [x for x in griglia() if x["nome"] == NOME]
    assert len(v) == 1
    v = v[0]
    pann = fb.Pannello.da_dati()
    dati = s22.carica(pann)
    S = sg.costruisci(dati, pann)
    r, info = p26.simula_eventi(v, S, pann)
    netta = r["netta"]
    vecchia = pd.read_csv(p26.QUI / "risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(netta.index)
    dif = (netta.reindex(com) - vecchia.reindex(com)).abs()
    ctl = (f"controllo sul 2016-2024: {len(com)} giorni in comune, scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {int((dif > 1e-6).sum())}, "
           f"correlazione {np.corrcoef(netta.reindex(com), vecchia.reindex(com))[0, 1]:.4f}, Sharpe salvata {cm.sharpe(vecchia):.3f} / rifatta {cm.sharpe(netta.reindex(com)):.3f}")
    print(ctl)
    anni = pann.date.year.to_numpy()
    ev_anno = {int(a): int(sum(1 for rr, j in S["start"]["VENERDI"] if anni[rr] == a)) for a in range(2016, 2027)}
    netta.to_csv(p26.QUI / "risultati/chiuso_serie_VENERDI_63_corto_completa.csv", header=["netto"])
    serie = netta[netta.index >= cm.INIZIO]
    m = cm.misura(serie, cm.spy_tenuto(), 26, "serie_nette · VENERDI|tenuta=63|lato=corto|contro=spy", tipo="E")
    m["costo_bp_giorno"] = float(r["costi"][r["costi"].index >= cm.INIZIO].mean() * 1e4)
    m["eventi_totali_2016_2026"] = info["eventi"]
    cm.salva(m, p26.QUI)
    come = (f"Comunicati degli utili (8-K voce 2.02) accettati di venerdi' (ora di New York): le azioni con evento attivo (63 giorni di borsa dal giorno di reazione) vendute a pesi uguali, SPY comprato per lo stesso valore; "
            f"meno di 10 titoli attivi = ferma. Eventi per anno: {ev_anno}; eventi totali {info['eventi']}. 8-K riscaricati fino all'11 dicembre 2026. "
            f"{ctl}. Costo medio nel periodo chiuso {m['costo_bp_giorno']:.2f} punti base al giorno. Tipo E (corto contro SPY): conto = serie + contanti.")
    cm.scrivi_md(m, p26.QUI, come)


if __name__ == "__main__":
    main()
