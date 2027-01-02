"""Il cambio di Londra delle 16: contro il movimento che lo precede; finestra, entrata, uscita."""
import itertools, numpy as np, pandas as pd
from forex.ricerca.prova_084.serate import *

if __name__ == "__main__":
    out = []
    for nome, cc in (("g8", H8), ("princ", PRINCIPALI), ("g8+nord", H8 + NORD)):
        J = JT(cc)
        for dur, en, (us, piu) in itertools.product((.25, .5, 1, 1.5, 2, 3), (16, 16 + 1 / 12, 16.25, 16.5), ((17, 0), (18, 0), (19, 0), (20, 0), (14, 1), (14, 2))):
            i0 = idl(en); z, r = zeta(idl(16 - dur), idl(16), J); z = np.nan_to_num(z); i1 = idl(us, piu)
            for so in (0, 1, 1.5, 2, 2.5):
                p = -np.sign(z) * (np.abs(z) > so) * .5; x, g, c, e = conto(p, i0, i1, cc, piu, 5); m = misura(x, g, c, e); out.append((nome, dur, round(en, 2), f"{us}+{piu}", so, *[m[k] for k in ("t", "t-5", "anno%", "disc%", "giorni", "lev", "pb", "sp")], *m["anni"]))
    d = pd.DataFrame(out, columns=["gruppo", "dur", "entra", "esce", "soglia", "t", "t-5", "anno", "disc", "giorni", "lev", "pb", "sp", *map(str, range(2016, 2021))]); d.to_csv(TMP / "londra1.csv", index=False)
    print(d.sort_values("t", ascending=False).groupby("gruppo").head(6).to_string(index=False)); d["lordo"] = d.pb; print(d[d.gruppo == "g8"].pivot_table(index=["dur", "soglia"], columns=["entra", "esce"], values="lordo").round(1).loc[[.25, .5, 1, 2]].iloc[:, :12].to_string())
