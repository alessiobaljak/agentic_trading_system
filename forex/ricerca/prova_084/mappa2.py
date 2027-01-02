"""Come mappa1 ma seguendo il movimento invece di andare contro; fino a 5 giorni."""
import sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.serate import *

if __name__ == "__main__":
    J = JT(H8); out = []; rng = np.random.default_rng(7)
    for en in range(6, 17):
        i0 = idx(en)
        for w in (4, 6, 8, 10, 12, 14, 16, 20):
            ia = i0 - 12 * w; ia[ia < 0] = np.nan; z, r = zeta(ia, i0, J); z = np.nan_to_num(z)
            for so in (.5, 1, 1.5, 2):
                for mes in (0, 1, 2, 3):
                    zz = np.roll(z, int(rng.integers(100, 1100)), 0) if mes else z; p = np.sign(zz) * (np.abs(zz) > so) / 3
                    for h, nn in ((20, 1), (44, 2), (68, 3), (116, 5)):
                        i1 = np.minimum(i0 + 12 * h, len(G) - 1); x, g, c, e = conto(p, i0, i1, H8, nn, 5 / nn); m = misura(x, g, c, e); out.append((mes, en, w, so, h, m["t"], m["t-5"], m["anno%"], m["disc%"], m["pb"], m["sp"], min(m["anni"]), *m["anni"]))
    d = pd.DataFrame(out, columns=["mes", "entra", "fin", "so", "dur", "t", "t5", "anno", "disc", "pb", "sp", "min", *map(str, range(2016, 2021))]); d.to_csv(TMP / "mappa2.csv", index=False)
    for mes in range(4): q = d[d.mes == mes]; print("mescolato" if mes else "vero", "media t", round(q.t.mean(), 2), "max", q.t.max(), "t>1", int((q.t > 1).sum()), "t>1.5", int((q.t > 1.5).sum()), "t>2", int((q.t > 2).sum()), "anni tutti in guadagno", int((q["min"] > 0).sum()))
    q = d[d.mes == 0]; print(q.sort_values("t", ascending=False).head(15).to_string(index=False)); print(q[(q.so == 1)].pivot_table(index=["dur", "fin"], columns="entra", values="t").round(1).to_string())
