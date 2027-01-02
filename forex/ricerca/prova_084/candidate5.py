"""Quinta serie: un tetto alla quota di una valuta sola, per i salti che non si possono fermare."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084 import ricette as r_
from forex.ricerca.prova_084.motore84 import conto
from forex.ricerca.prova_084.prova_motore import scheda

if __name__ == "__main__":
    for n in (1, 2, 3):
        x, v = r_.senza_tetto(n); a = np.abs(x[60:]); print("ricetta", n, "quota per valuta: mediana, 95, 99, massimo", np.round([np.median(a), *np.percentile(a, [95, 99]), a.max()], 2), "massimo per valuta", dict(zip(v, np.abs(x).max(0).round(1))))
        for t in ((1, 1.5, 2) if n == 1 else (1.5,)): scheda(f"ricetta {n}, tetto {t}", conto(np.clip(x, -t, t), v, 19, 5.0, dentro=True))
    x, v = r_.senza_tetto(1)
    for k in (1.25, 1.5, 2): scheda(f"ricetta 1, tetto 1.5, rischio x {k}", conto(np.clip(x * k, -1.5, 1.5), v, 19, 5.0, dentro=True))
