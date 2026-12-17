"""Prova 27, periodo chiuso 2025-2026: versione fissata «SC_13D | tenuta 5 | lato lungo | contro SPY».
Riusa senza modificarli prova.py (carica, attivi, controlla_ingressi, simula), griglia.py e prova_018/fabbrica.py; cambia solo la fine dei dati (11 dicembre 2026):
prezzi Alpaca estesi e moduli SEC riscaricati da `chiuso_scarica.py` in `dati/chiuso_p27_sec/`. Come scritto nelle regole («si cercano anche i moduli nuovi SCHEDULE 13D»)
il modulo «SCHEDULE 13D» depositato dal dicembre 2024 vale come «SC 13D»: la sola differenza e' questa rimappatura del nome del modulo prima di `date_segnale`.
Il conto gira intero dal 2016 e si tiene dal 2 gennaio 2025. Lancio: python3 -m stock.ricerca.prova_027.chiuso_2025_2026"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(27)   # PRIMA di ogni lettura di dati del 2025
cg.attiva()
from stock.ricerca.prova_018 import fabbrica as fb  # noqa: E402
from stock.ricerca.prova_027 import prova as p27  # noqa: E402
from stock.ricerca.prova_027.griglia import griglia  # noqa: E402

NOME = "SC_13D|tenuta=5|lato=lungo|contro=spy"
p27.SEC27 = p27.RADICE / "stock/ricerca/dati/chiuso_p27_sec"
p27.SIMB_CIK = p27.RADICE / "stock/ricerca/dati/chiuso_p22_sec/simboli_cik.json"
_date_segnale = p27.date_segnale


def date_segnale_esteso(righe, segnale):
    return _date_segnale([["SC 13D" if r[0] == "SCHEDULE 13D" else r[0], *r[1:]] for r in righe], segnale)


p27.date_segnale = date_segnale_esteso


def main():
    v = [x for x in griglia() if x["nome"] == NOME]
    assert len(v) == 1
    v = v[0]
    pann = fb.Pannello.da_dati()
    dati = p27.carica(pann)
    non_prest = p27.matrice_non_prestabili(pann).astype(float)
    prima = int(np.flatnonzero(pann.ammessi.any(1))[0]) - 1
    A, grezzi, entrati = p27.attivi(dati, pann, v["segnale"], v["tenuta"])
    p27.controlla_ingressi(dati, pann, A, v["segnale"], v["tenuta"])
    r, r3, giorni_on = p27.simula(A, v["lato"], pann, non_prest, prima)
    netta = r["netta"]
    vecchia = pd.read_csv(p27.QUI / "risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(netta.index)
    dif = (netta.reindex(com) - vecchia.reindex(com)).abs()
    ctl = (f"controllo sul 2016-2024: {len(com)} giorni in comune, scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {int((dif > 1e-6).sum())}, "
           f"giorni con posizione prima {int((vecchia != 0).sum())} / ora (stesso periodo) {int((netta.reindex(com) != 0).sum())}")
    print(ctl)
    date = pann.date
    on = A.sum(1) >= p27.MIN_TITOLI
    giorni_on_chiuso = int((on & (date >= cm.INIZIO)).sum())
    eventi_chiuso = sum(1 for j in dati for f in p27.date_segnale(dati[j], "SC_13D") if f >= "2025-01-01")
    netta.to_csv(p27.QUI / "risultati/chiuso_serie_SC13D_5_lungo_completa.csv", header=["netto"])
    serie = netta[netta.index >= cm.INIZIO]
    m = cm.misura(serie, cm.spy_tenuto(), 27, "serie_nette · SC_13D|tenuta=5|lato=lungo|contro=spy", tipo="E")
    m["giorni_con_almeno_5_titoli"] = giorni_on_chiuso
    m["depositi_13d_2025_2026_nel_pannello"] = eventi_chiuso
    cm.salva(m, p27.QUI)
    come = (f"Nuovi depositi SC 13D (e «SCHEDULE 13D»): i titoli con evento attivo (5 giorni di borsa) comprati a pesi uguali, SPY venduto per lo stesso valore; con meno di 5 titoli attivi la posizione e' ferma a zero. "
            f"Depositi 13D del 2025-2026 sui titoli del pannello: {eventi_chiuso}; giorni del periodo chiuso con almeno 5 titoli attivi (cioe' con posizione): {giorni_on_chiuso} su {m['giorni']}. "
            f"Eventi grezzi / entrati su tutto il periodo: {grezzi} / {entrati}. {ctl}. "
            f"ATTENZIONE: i giorni con rendimento diverso da zero sono pochi, quindi «giorni in guadagno» e lo Sharpe contano quasi solo rumore (come gia' nel 2016-2024: 3 giorni con posizione su 2.201). Tipo E (lungo contro SPY): conto = serie + contanti.")
    cm.scrivi_md(m, p27.QUI, come)


if __name__ == "__main__":
    main()
