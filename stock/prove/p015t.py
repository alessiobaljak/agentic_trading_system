"""La taratura del banco di prova con la prova 15 sullo SPY («T15»): **non è una prova nuova** e non entra nel conto delle prove. Il
programma è in `banco_lotto0_taratura.py`, le attese scritte prima del calcolo in `banco/TARATURA_T15.md`; il nome di questo file serve
solo al lavoro di GitHub, che accetta i programmi «pNNN» più una lettera.

    python -m stock.prove.p015t            # gira su GitHub (azioni-ricerca, prova=p015t): scrive banco/T15_risultati.md
    python -m stock.prove.p015t --finta    # dati finti, senza rete: non scrive niente
"""
import sys

from stock.prove.banco_lotto0_taratura import main

if __name__ == "__main__":
    main(sys.argv[1:])
