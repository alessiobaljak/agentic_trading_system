"""Controllo del conto minuto per minuto (forex/ricerca/prova_056): alle 17:00 la griglia deve dare il conto del giorno senza gli interessi."""
import inspect
import numpy as np
from forex.ricerca.prova_056 import motore as M, calcolo as C


def main():
    z, S, _ = M.segnali()
    prep = M.prepara(M.TUTTE)
    serie, fatte, contrib, voci, mis = M.simula(M.GRUPPI["48"], S, prep, 5, 0.15, M.TETTO)
    testo = inspect.getsource(C.dentro_il_giorno).replace("rel = griglia.min(axis=1) / prima_di", "return griglia, prima_di\n    rel = 0")
    spazio = dict(vars(C))
    exec(testo, spazio)
    griglia, prima = spazio["dentro_il_giorno"](fatte, serie, prep)
    interessi = (voci["incassati"] + voci["pagati"]).sum(axis=1) * prima
    scarto = (griglia[:, -1] - (serie.to_numpy() * prima - interessi)) / prima
    i = int(np.argmax(np.abs(scarto)))
    print("differenza massima", float(np.abs(scarto).max()), M.CAL[i].date(), "giorni oltre 0,0001:", int((np.abs(scarto) > 1e-4).sum()))


if __name__ == "__main__":
    main()
