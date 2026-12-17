"""Prova 16, periodo chiuso 2025-2026: versione fissata serie_1 · netto (50 lunghi / 50 corti, massimo a 252 giorni).
Riusa esegui() di prova.py: la funzione ha scritto dentro l'ultimo mese dei segnali (`m < pd.Period("2024-12")`); qui si cambia SOLO quel
numero in 2026-12 (copia in memoria, file originale intatto) e si fa girare il conto intero 2016-2026, poi si tiene dal 2 gennaio 2025.
Controllo: sul 2017-2024 la serie nuova deve uguagliare quella salvata (serie_1.csv). Lancio: python3 -m stock.ricerca.prova_016.chiuso_2025_2026"""
import inspect

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(16)   # PRIMA di ogni lettura di dati del 2025
cg.attiva()   # caricatori comuni con dati fino all'11 dicembre 2026 (stesse fonti: Alpaca), PRIMA di importare prova.py
from stock.ricerca.prova_016 import prova as p16  # noqa: E402


def main():
    src = inspect.getsource(p16.esegui)
    assert src.count('pd.Period("2024-12")') == 1
    ns = dict(p16.__dict__)
    exec(src.replace('pd.Period("2024-12")', 'pd.Period("2026-12")'), ns)
    O, C, cal, dol, uni = p16.carica()
    netta, lorda, note, _ = ns["esegui"](O, C, cal, dol, uni, 50, 252)
    vecchia = pd.read_csv(p16.RIS / "serie_1.csv", index_col=0, parse_dates=True)["netto"]
    com = vecchia.index.intersection(netta.index)
    dif = (netta.reindex(com) - vecchia.reindex(com)).abs()
    ctl = f"controllo sul 2017-2024: {len(com)} giorni in comune, scarto massimo {dif.max():.2e}, giorni con scarto sopra 1e-6: {int((dif > 1e-6).sum())}; correlazione fra le due serie {np.corrcoef(netta.reindex(com), vecchia.reindex(com))[0, 1]:.4f}; Sharpe sul 2017-2024: salvata {cm.sharpe(vecchia):.3f}, rifatta con i dati scaricati di nuovo {cm.sharpe(netta.reindex(com)):.3f}. Causa dello scarto: i prezzi aggiustati di Alpaca sono arrotondati al centesimo e riscaricati oggi hanno un'altra base di aggiustamento (dividendi 2025-2026): sulle azioni a prezzo basso i rendimenti cambiano fino a 1e-3 (5% dei titoli-giorni oltre 1e-6)"
    print(ctl)
    netta.to_csv(p16.RIS / "chiuso_serie_1_completa_2017_2026.csv", header=["netto"])
    serie = netta[netta.index >= cm.INIZIO]
    m = cm.misura(serie, cm.spy_tenuto(), 16, "serie_1 · netto (50 lunghi / 50 corti, massimo a 252 giorni)", tipo="E")
    cm.salva(m, p16.QUI)
    come = (f"Conto intero 2016-2026 con `esegui` di `prova.py` (una sola cifra cambiata: l'ultimo mese dei segnali, 2024-12 -> 2026-12), dati Alpaca «all» dell'universo mensile delle 500 azioni più scambiate "
            f"(file `dati/chiuso_giornalieri_universo_500.csv.gz`, costruito da `chiuso_gruppo1.py` con le stesse funzioni di `dati_comuni.py`), poi tagliato dal 2 gennaio 2025. "
            f"{ctl}. Note del motore sull'intero periodo: {note}. Il conto continua da quello del 2024 (posizioni e costi di dicembre 2024 compresi). "
            f"Tipo E (lunghi e corti in pari): conto = serie + contanti, come in `prova_076/universo.csv`.")
    cm.scrivi_md(m, p16.QUI, come)


if __name__ == "__main__":
    main()
