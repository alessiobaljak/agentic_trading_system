"""Per ogni ora del giorno: il movimento di quell'ora torna indietro o continua? Entrata appena finita, durate da 4 ore a 5 giorni; gruppi di coppie; anni."""
from __future__ import annotations
import sys
import numpy as np, pandas as pd
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI, SCANDINAVE, EMERGENTI
from forex.ricerca.prova_084.base import TMP
from forex.ricerca.prova_084.esplora2 import G, E, GIORNO, loc

C = np.load(TMP / "C.npy"); YY = GIORNO.year.to_numpy(); N = len(G)
GR = {"g8": PRINCIPALI + INCROCI, "nord": [c for c in SCANDINAVE if "DKK" not in c], "emer": [c for c in EMERGENTI if "TRY" not in c]}


def kernel(cc, passo, dur, taglio=3.0, soglia=0.0, mesc=0):
    """passo in griglie (6 = mezz'ora); per ogni slot del giorno: punti base per unità di z e t, a ogni durata."""
    J = [TUTTE.index(c) for c in cc]; m = np.asarray((loc.hour * 60 + loc.minute - 1020) % 1440) // 5; out = []; rng = np.random.default_rng(mesc)
    for s in range(0, 288, passo):
        k = np.flatnonzero(m == s); k = k[(k >= passo) & (k < N - 1)]; r = C[k][:, J] - C[k - passo][:, J]      # movimento che finisce allo slot s
        v = np.sqrt(pd.DataFrame(r.astype(float) ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy()); z = np.clip(r / v, -taglio, taglio); z = np.where(np.abs(z) > soglia, z, np.where(np.isfinite(z), 0, np.nan))
        if mesc: z = np.roll(z, int(rng.integers(100, len(k) - 100)), 0)
        for h in dur:
            f = np.minimum(k + 12 * h, N - 1); y = np.clip(E[f][:, J] - E[k][:, J], -.05, .05); p = z * y; x = np.nansum(p, 1); n = np.nansum(np.abs(z) * np.isfinite(y)); a = YY[k]
            out.append(((17 + s * 5 / 60) % 24, h, 1e4 * x.sum() / n, x.mean() / x.std() * np.sqrt(len(x) / max(1, h / 24)), *[1e4 * x[a == q].sum() / len(x) * 5 / len(J) for q in range(2016, 2021)]))
    return pd.DataFrame(out, columns=["fine", "dur", "pb", "t", *map(str, range(2016, 2021))])


if __name__ == "__main__":
    for gr, cc in GR.items():
        d = kernel(cc, int(sys.argv[1]), (4, 12, 24, 48, 120), soglia=float(sys.argv[2])); d["v"] = d.pb.round(1).astype(str) + "/" + d.t.round(1).astype(str); m = kernel(cc, int(sys.argv[1]), (4, 12, 24, 48, 120), soglia=float(sys.argv[2]), mesc=5)
        print(gr, "media di t al quadrato: vero", round((d.t ** 2).mean(), 2), "mescolato", round((m.t ** 2).mean(), 2)); print(d.pivot_table(index="dur", columns="fine", values="v", aggfunc="first").to_string())
