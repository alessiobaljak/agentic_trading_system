"""Pezzo usato da candidate3 e candidate4: il movimento delle 15-17 di New York con mezzo peso, solo quello per i due dollari oceanici (forma provata e non congelata)."""
from forex.ricerca.prova_084.ricette import OCEANICHE, ORA, fascia
from forex.ricerca.prova_084.segnale84 import mossa, scala


def con_pomeriggio(z): p = -scala(mossa(fascia(15, 17), ORA, 48)); u = z + .5 * p; u[:, OCEANICHE] = p[:, OCEANICHE]; return u
