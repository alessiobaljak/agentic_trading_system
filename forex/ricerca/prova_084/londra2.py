"""Il cambio di Londra a livello di valute, con lo stato delle offerte di euro e sterlina rispetto alla stessa ora dei 40 giorni prima: entra alle 16:01 di Londra contro la mezz'ora prima, esce alle 17, 18, 19, 20 di Londra."""
import itertools, numpy as np, pandas as pd
from forex.ricerca.prova_084.serate import *

if __name__ == "__main__":
    J = JT(H8); i0 = idl(16); ia = {d: idl(16 - d) for d in (.25, .5, 1)}; out = []
    st = {}
    for n in ("EURUSD", "GBPUSD"):
        nn = np.maximum(conta(n, "n", ia[.5], i0), 1); st[n] = {"att": rel(np.log(nn), 40), "diff": rel(np.log(np.maximum(conta(n, "dmn", ia[.5], i0), 1e-9) / nn), 40), "prof": rel(np.log(np.maximum(conta(n, "qan", ia[.5], i0) + conta(n, "qvn", ia[.5], i0), 1e-6) / nn), 40)}
    m = {k: (st["EURUSD"][k] + st["GBPUSD"][k]) / 2 for k in ("att", "diff", "prof")}; filtri = {"tutti": np.ones(len(GG), bool), "attività alta": m["att"] > .5, "differenza larga": m["diff"] > .5, "profondità bassa": m["prof"] < -.5, "larga e sottile": (m["diff"] > 0) & (m["prof"] < 0), "stretta": m["diff"] < 0, "fine mese": (pd.Series(np.arange(len(GG))).groupby([GG.year, GG.month]).cumcount(ascending=False) < 2).to_numpy()}
    for (f, v), d, so, us in itertools.product(filtri.items(), ia, (1, 1.5, 2, 2.5), (17, 18, 19, 20)):
        z, r = zeta(ia[d], i0, J); z = np.nan_to_num(z); p = -np.sign(z) * (np.abs(z) > so) * .7 * v[:, None]; x, g, c, e = conto(p, i0, idl(us), H8, 0, 5)
        if (e > 0).sum() < 40: continue
        q = misura(x, g, c, e); out.append((f, d, so, us, *[q[k] for k in ("t", "t-5", "anno%", "disc%", "giorni", "lev", "pb", "sp")], min(q["anni"]), *q["anni"]))
    d = pd.DataFrame(out, columns=["filtro", "finestra", "soglia", "esce", "t", "t5", "anno", "disc", "giorni", "lev", "pb", "sp", "min", *map(str, range(2016, 2021))]); print(len(d), "t>2", int((d.t > 2).sum()), "t>3", int((d.t > 3).sum()), "cinque su cinque", int((d["min"] > 0).sum())); print(d.sort_values("t", ascending=False).groupby("filtro").head(2).to_string(index=False)); print(d.groupby("filtro")[["t", "pb", "sp"]].mean().round(2).to_string())
