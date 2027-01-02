"""La sera: durate lunghe, finestra a mezz'ore, attesa fra fine finestra ed entrata."""
import itertools, sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.serate import *


def prova(cc, ini, fine, en, us, piu, so, lev1=.5):
    J = JT(cc); z, r = zeta(idx(ini, 0 if 17 <= ini else -1), idx(fine, 0 if 17 <= fine else -1), J); z = np.nan_to_num(z); p = -np.sign(z) * (np.abs(z) > so) * lev1 / (1 + piu) * 2
    return conto(p, idx(en), idx(us, piu), cc, 1 + piu, 5 / (1 + piu))


if __name__ == "__main__":
    out = []
    for nome, cc in (("g8", H8), ("incroci", INCROCI)):
        for ini, fine in itertools.product((14, 14.5, 15, 15.5, 16, 16.5), (16.5, 17.5, 18, 18.5, 19, 19.5)):
            if fine <= ini: continue
            for us, piu in ((15, 1), (15, 2), (15, 3), (15, 4), (15, 9)):
                for so in (1, 1.5, 2):
                    x, g, c, e = prova(cc, ini, fine, max(19, fine), us, piu, so); m = misura(x, g, c, e); out.append((nome, ini, fine, piu, so, *[m[k] for k in ("t", "t-5", "anno%", "disc%", "giorni", "lev", "pb", "sp")], *m["anni"]))
    d = pd.DataFrame(out, columns=["gruppo", "ini", "fine", "piu", "soglia", "t", "t-5", "anno", "disc", "giorni", "lev", "pb", "sp", *map(str, range(2016, 2021))]); q = d[(d.soglia == 1.5)]
    print(q.pivot_table(index=["gruppo", "ini", "fine"], columns="piu", values="t-5").round(2).unstack("fine").to_string()); print(d.sort_values("t-5", ascending=False).head(10).to_string(index=False))
