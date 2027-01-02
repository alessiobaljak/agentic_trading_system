"""Controllo 15.5: guide prese da giorni a caso (stessa ora), guadagno prima delle spese. 50 volte sui soli segnali delle guide; 10 volte la versione intera."""
import time

import numpy as np
import pandas as pd

from forex.ricerca.prova_089 import comune as C, comune_prova as P, motore as M, segnali as S

SOLO_GUIDE = (0, 1, 2, 3, 4, 5, 11)

serie = S.serie_della_prova()
g = C.giorni_di_scambio()
prezzi = M.prezzi(M.SCELTE, g, C.griglia(g))
righe = []
for nome, usati, volte in (("solo_guide", SOLO_GUIDE, 50), ("versione_intera", tuple(range(16)), 10)):
    for i in range(volte):
        c, ex, W, mese, F, valida = P.giro(serie, usati=usati, mescola=np.random.default_rng(89000 + i))
        del c, ex
        op = M.simula(F, valida, prezzi, M.SCELTE, g)
        op = M.spese_di(op, serie, prezzi, g, senza=True)
        n = len(op)
        righe.append({"ora_controllo": time.strftime("%H:%M UTC", time.gmtime()), "quale": nome, "giro": i, "operazioni": n,
                      "somma_prima_delle_spese": float(0.5 * op["prima"].sum()) if n else 0.0,
                      "media_per_operazione": float(op["prima"].mean()) if n else 0.0})
        pd.DataFrame(righe).to_csv(C.QUI / "controllo_mescolate.csv", index=False)
        print(nome, i, n, flush=True)
print("finito")
