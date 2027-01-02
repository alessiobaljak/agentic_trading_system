"""Un voto solo di liquidità dalle offerte (attività, profondità, differenza) contro l'orologio: quale spiega meglio i movimenti che tornano indietro e quelli che continuano?"""
import sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.serate import *


def voti(nome):
    o = off(nome); n = o["n"].clip(lower=1); v = {"att": np.log(n), "prof": np.log((o["qan"] + o["qvn"]).clip(lower=1e-6) / n), "diff": -np.log((o["dmn"] / n).clip(lower=1e-7)), "fl": np.log1p(o["fl"].abs())}
    return pd.DataFrame({k: x.rolling(6, min_periods=1).mean().rolling(288 * 20, min_periods=288 * 5).rank(pct=True) for k, x in v.items()})


if __name__ == "__main__":
    J = JT(H8); dr = np.clip(np.nan_to_num(np.diff(C[:, J].astype(float), axis=0, prepend=np.nan)), -.02, .02); V = sum(voti(n) for n in sys.argv[1].split(",")) / len(sys.argv[1].split(",")); i0 = idx(19); ok = np.isfinite(i0) & (i0 > 300); k = np.where(ok, i0, 300).astype(int); sera = np.asarray((loc.hour >= 15) & (loc.hour < 20)); righe = []
    def prova(nome, peso):
        cs = np.cumsum(dr * np.nan_to_num(np.asarray(peso, float))[:, None], 0); m = cs[k] - cs[k - 288]; m[~ok] = np.nan; z = np.clip(m / np.sqrt(pd.DataFrame(m ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy()), -3, 3); r = {}
        for h in (20, 44, 68):
            i1 = np.minimum(i0 + 12 * h, len(G) - 1); y = np.clip(prendi(E, i1, J) - prendi(E, i0, J), -.04, .04); p = np.nansum(z * y, 1); w = np.nansum(np.abs(z) * np.isfinite(y)); r[h] = f"{1e4 * p.sum() / w:.1f}/{p.mean() / p.std() * np.sqrt(len(p)):.1f}"; a = [1e4 * p[ANNI == q].sum() / np.nansum((np.abs(z) * np.isfinite(y))[ANNI == q]) for q in range(2016, 2021)]
        righe.append(pd.Series(r | {"anni68": np.round(a, 1).tolist()}, name=nome))
    prova("orologio sera", sera); prova("orologio resto", ~sera); prova("giorno - sera", np.where(sera, -1, 1)); liq = {"att": V.att, "prof": V.prof, "diff": V["diff"], "att+prof": (V.att + V.prof) / 2, "att+diff": (V.att + V["diff"]) / 2, "tutte": (V.att + V.prof + V["diff"]) / 3}
    for n, v in liq.items():
        v = v.to_numpy(); prova(n + " basso <.2", v < .2); prova(n + " basso <.35", v < .35); prova(n + " alto >.65", v > .65); prova(n + " lineare", v - .5)
    v = liq["tutte"].to_numpy(); m = np.nanmedian(v[sera]); prova("sera e poco liquido", sera & (v < m)); prova("sera e piu liquido", sera & (v >= m)); prova("resto e poco liquido", ~sera & (v < .35)); prova("resto e liquido", ~sera & (v >= .35)); print(pd.DataFrame(righe).to_string())
