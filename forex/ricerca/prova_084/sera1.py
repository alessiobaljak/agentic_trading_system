"""La sera: quale finestra, quale entrata, quale uscita, quali coppie, quali pesi."""
import itertools, numpy as np, pandas as pd
from forex.ricerca.prova_084.serate import *

if __name__ == "__main__":
    out = []
    for nome, cc in (("g8", H8), ("g8+nord", H8 + NORD), ("tutte", TUTTI), ("incroci", INCROCI), ("princ", PRINCIPALI)):
        J = JT(cc)
        for ini, en, (us, piu) in itertools.product((14, 15, 16, 17), (18.5, 19, 19.5, 20), ((3, 0), (8, 0), (11, 0), (15, 0), (11, 1), (15, 1), (15, 2))):
            i0 = idx(en); z, r = zeta(idx(ini, 0 if ini == 17 else -1), i0, J); z = np.nan_to_num(z); i1 = idx(us, piu)
            for so in (1, 1.5, 2, 2.5):
                for pe in ("uguali", "z"):
                    p = -np.sign(z) * (np.abs(z) > so) * (1 if pe == "uguali" else np.minimum(np.abs(z), 4) / 2) / (1 + piu) * .5; x, g, c, e = conto(p, i0, i1, cc, 1 + piu, 5 / (1 + piu)); m = misura(x, g, c, e); out.append((nome, ini, en, f"{us}+{piu}", so, pe, *[m[k] for k in ("t", "t-5", "anno%", "disc%", "giorni", "lev", "pb", "sp")], *m["anni"]))
    d = pd.DataFrame(out, columns=["gruppo", "ini", "entra", "esce", "soglia", "pesi", "t", "t-5", "anno", "disc", "giorni", "lev", "pb", "sp", *map(str, range(2016, 2021))]); d.to_csv(TMP / "sera1.csv", index=False); d["min"] = d[[str(a) for a in range(2016, 2021)]].min(axis=1); print(len(d), "con cinque anni su cinque", int((d["min"] > 0).sum()))
    print(d.sort_values("t", ascending=False).groupby("gruppo").head(4).to_string(index=False)); print(d.pivot_table(index=["ini", "entra"], columns="esce", values="t-5", aggfunc="mean").round(2).to_string())
