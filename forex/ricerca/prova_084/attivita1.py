"""I movimenti fatti con tante offerte e quelli fatti con poche: il rendimento delle 24 ore prima delle 19 spezzato per quinti di una misura delle offerte (assoluta, contro i 20 giorni prima). Quale pezzo torna indietro?"""
import sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.serate import *


def quinti(nome, misura_, nq=5):
    o = off(nome); n = o["n"].clip(lower=1)
    v = {"attivita": o["n"], "differenza": o["dmn"] / n, "profondita": (o["qan"] + o["qvn"]) / n, "flusso": o["fl"].abs(), "squilibrio": (o["sqn"] / n).abs(), "efficienza": np.log(o["mid"]).diff().abs() / o["mosse"].clip(lower=1)}[misura_]
    v = v.rolling(3, min_periods=1).mean(); s = [v.shift(1).rolling(288 * 20, min_periods=288 * 5).quantile(k / nq) for k in range(1, nq)]; return np.where(v.notna(), sum((v > x).astype(int) for x in s), -1)


if __name__ == "__main__":
    J = JT(H8); nome = sys.argv[1]; pas = C[:, J].astype(float); dr = np.diff(pas, axis=0, prepend=np.nan); dr = np.clip(np.nan_to_num(dr), -.02, .02)
    for en in [float(x) for x in sys.argv[2].split(",")]:
        i0 = idx(en); ok = np.isfinite(i0) & (i0 > 300); k = np.where(ok, i0, 300).astype(int); out = []
        for mi in ("attivita", "differenza", "profondita", "flusso", "squilibrio", "efficienza", "ora"):
            q = quinti(nome, mi) if mi != "ora" else np.asarray((loc.hour >= 15) | (loc.hour < 0)).astype(int); riga = {}
            for b in range(5 if mi != "ora" else 2):
                cs = np.cumsum(dr * (q == b)[:, None], 0); m = cs[k] - cs[k - 288]; m[~ok] = np.nan; z = m / np.sqrt(pd.DataFrame(m ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy()); z = np.clip(z, -3, 3)
                for h in (20, 44, 68):
                    i1 = np.minimum(i0 + 12 * h, len(G) - 1); y = np.clip(prendi(E, i1, J) - prendi(E, i0, J), -.04, .04); p = np.nansum(z * y, 1); w = np.nansum(np.abs(z) * np.isfinite(y)); riga[(h, b)] = f"{1e4 * p.sum() / w:.1f}/{p.mean() / p.std() * np.sqrt(len(p)):.1f}"
            out.append(pd.Series(riga, name=mi))
        d = pd.DataFrame(out).sort_index(axis=1); print(nome, "entrata", en); print(d.to_string())
