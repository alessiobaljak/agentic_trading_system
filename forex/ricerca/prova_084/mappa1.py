"""Ogni finestra del giorno (inizio, lunghezza): andare contro il movimento oltre z, tenere 20, 44 o 68 ore; 28 coppie, spese vere. Mappa dei t, e la stessa mappa su segnali spostati di giorni."""
import sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.serate import *

if __name__ == "__main__":
    so = float(sys.argv[1]); J = JT(H8); out = []; rng = np.random.default_rng(7)
    for en in list(range(18, 24)) + list(range(0, 17)):
        i0 = idx(en)
        for w in (.5, 1, 2, 3, 4, 6, 8, 12, 16, 24):
            ia = i0 - 12 * w; ia[ia < 0] = np.nan; z, r = zeta(ia, i0, J); z = np.nan_to_num(z)
            for mes in (0, 1):
                zz = np.roll(z, int(rng.integers(100, 1100)), 0) if mes else z; p = -np.sign(zz) * (np.abs(zz) > so) / 3
                for h, nn in ((20, 1), (44, 2), (68, 3)):
                    i1 = np.minimum(i0 + 12 * h, len(G) - 1); x, g, c, e = conto(p, i0, i1, H8, nn, 5 / 3); m = misura(x, g, c, e); out.append((mes, en, w, h, m["t"], m["t-5"], m["pb"], min(m["anni"])))
    d = pd.DataFrame(out, columns=["mes", "entra", "fin", "dur", "t", "t5", "pb", "min"])
    for mes in (0, 1): q = d[d.mes == mes]; print("mescolato" if mes else "vero", "media t", round(q.t.mean(), 2), "t>1.5", int((q.t > 1.5).sum()), "t>2", int((q.t > 2).sum()), "t>2.5", int((q.t > 2.5).sum()), "anni tutti in guadagno", int((q["min"] > 0).sum()))
    print(d[(d.mes == 0) & (d.dur == 68)].pivot_table(index="fin", columns="entra", values="t", sort=False).round(1).to_string()); print(d[(d.mes == 0) & (d.dur == 20)].pivot_table(index="fin", columns="entra", values="t", sort=False).round(1).to_string())
