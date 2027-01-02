"""Ricetta congelata 1 (e 3) con l'esecuzione più difficile: scarto cinque volte più grande a ogni ordine, ordini in ritardo di mezz'ora, una, due e nove ore con il segnale delle 19, solo coppie col dollaro."""
import numpy as np, pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_084.ricette import *
from forex.ricerca.prova_084.prova_motore import scheda

if __name__ == "__main__":
    for n in (1, 3):
        x, v = voluti(n)
        for ora in (19.5, 20, 21, 4): scheda(f"ricetta {n}, ordini alle {ora}", conto(x, v, ora, LEVA))
        vecchio = spese.SCARTO; spese.SCARTO = (0.0001, 0.0005); scheda(f"ricetta {n}, scarto 0,01% a ordine", conto(x, v, ORA, LEVA)); scheda(f"ricetta {n}, scarto 0,01% e differenza doppia", conto(x, v, ORA, LEVA, 2.0)); spese.SCARTO = vecchio
        scheda(f"ricetta {n}, solo coppie col dollaro", conto(x, v, ORA, LEVA, solo_dollaro=True))
