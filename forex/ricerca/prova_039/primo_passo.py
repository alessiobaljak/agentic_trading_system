"""Prova 039, primo passo: i casi coppia per coppia, due processi. python3 -m forex.ricerca.prova_039.primo_passo [coppie...]"""
import sys
from multiprocessing import Pool
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_039 import prova_039 as p

if __name__ == "__main__":
    p.CASA.mkdir(parents=True, exist_ok=True)
    coppie = sys.argv[1:] or TUTTE
    with Pool(min(2, len(coppie))) as pool:
        for i, c in enumerate(pool.imap_unordered(p.casi, coppie)):
            print(c, end=" ", flush=True)
    print()
