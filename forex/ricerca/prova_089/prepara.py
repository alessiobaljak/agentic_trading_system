"""Prezzi di ogni coppia sugli istanti (in dati/p089/griglia)."""
from multiprocessing import Pool
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_089 import comune as C, motore as M


def uno(c):
    g = C.giorni_di_scambio()
    M.prepara(c, C.griglia(g), C.da_locale(g, 17, C.NY))
    return c


if __name__ == "__main__":
    with Pool(2) as p:
        for c in p.imap_unordered(uno, TUTTE):
            print(c, flush=True)
    print("finito")
