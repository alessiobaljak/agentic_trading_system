import numpy as np
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_022.comune import DATI


def tabelle(dur, taglio=None):
    """tab[coppia] = (candele, giorni); taglio = indice di una delle tabelle troncate."""
    tab = {}
    for c in TUTTE:
        z = np.load(DATI / f"{c}.npz")
        p = f"d{dur}_" if taglio is None else f"t{dur}_{taglio}_"
        if p + "slot" not in z.files:
            continue
        t = {k: z[p + k] for k in ("slot", "o", "h", "l", "c", "n", "entra")}
        g = {k: z[("g_" if taglio is None else p + "g") + k] for k in ("g", "H", "L")}
        tab[c] = (t, g)
    return tab
