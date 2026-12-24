"""Motore comune delle prove 160 e 161: strutture di opzioni sullo SPY con le barre vere al minuto (REGOLE.md)."""
import glob, itertools
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd

CART = Path(__file__).resolve().parents[1] / "dati" / "opzioni"
M0, M1 = 570, 976                      # 9:30-16:15
TASSA, CAPITALE, RISCHIO, VECCHIO = 0.04, 10000.0, 0.10, 5


class Giorno:
    """Una scadenza: prezzi per tipo e strike, una riga per minuto."""
    def __init__(self, f, s, m0=M0, m1=M1):
        d = pd.read_parquet(f); self.m0, self.n = m0, m1 - m0; self.s = s      # s: chiusura dello SPY a ogni minuto (riempita in avanti)
        self.vw, self.c, self.kmin = {}, {}, {}
        for t in "PC":
            x = d[(d.tipo == t) & (d["min"] >= m0) & (d["min"] < m1)] if len(d) else d
            if not len(x): self.vw[t] = None; continue
            k0, k1 = int(x.k.min()), int(x.k.max()); self.kmin[t] = k0
            for nome in ("vw", "c"):
                a = np.full((self.n, k1 - k0 + 1), np.nan); a[x["min"].to_numpy() - m0, (x.k.to_numpy() - k0).astype(int)] = x[nome].to_numpy(); getattr(self, nome)[t] = a
            a = pd.DataFrame(self.c[t]).ffill(limit=VECCHIO).to_numpy(); self.c[t] = a

    def _col(self, a, t, k):
        if self.vw.get(t) is None: return None
        j = int(k) - self.kmin[t]
        return a[t][:, j] if 0 <= j < a[t].shape[1] else None

    def intr(self, t, k):
        return np.maximum(self.s - k, 0) if t == "C" else np.maximum(k - self.s, 0)

    def serie(self, t, k, campo, extra=0.01):
        """Prezzo a ogni minuto: barra del minuto, poi ultima chiusura entro 5 minuti, poi intrinseco più extra."""
        c = self._col(self.c, t, k); i = self.intr(t, k) + extra
        if c is None: return i
        if campo == "vw":
            v = self._col(self.vw, t, k); c = np.where(np.isnan(v), c, v)
        return np.where(np.isnan(c), i, c)

    def vero(self, t, k, m):
        c = self._col(self.c, t, k)
        return c is not None and np.isfinite(c[m - self.m0])

    def mossa(self, m):
        """Call più put allo strike intero più vicino."""
        k = int(round(self.s[m - self.m0]))
        if not (self.vero("C", k, m) and self.vero("P", k, m)): return np.nan
        return self.serie("C", k, "vw")[m - self.m0] + self.serie("P", k, "vw")[m - self.m0]


def gambe(strutt, s, dist, ala):
    """Lista di (tipo, strike, segno): -1 venduta, +1 comprata."""
    g = []
    if strutt in ("PS", "IC"): k = int(np.floor(s - dist)) if dist > 0 else int(round(s)); g += [("P", k, -1), ("P", k - ala, 1)]
    if strutt in ("CS", "IC"): k = int(np.ceil(s + dist)) if dist > 0 else int(round(s)); g += [("C", k, -1), ("C", k + ala, 1)]
    return g


def contratti(ala, premio):
    return max(1, int(RISCHIO * CAPITALE // max(100 * (ala - premio), 1)))


def spy_minuti(simbolo="SPY"):
    fs = sorted(glob.glob(str(CART / simbolo / "minuti_*.parquet")))
    d = pd.concat([pd.read_parquet(f) for f in fs]).drop_duplicates("t"); t = d["t"]
    d["g"] = t.dt.tz_localize(None).dt.normalize(); d["min"] = t.dt.hour * 60 + t.dt.minute
    d = d[(d["min"] >= M0) & (d["min"] < M1)]
    p = d.pivot(index="g", columns="min", values="c").reindex(columns=range(M0, M1)).ffill(axis=1).bfill(axis=1)
    vol = d[d["min"] < 960].pivot_table(index="g", columns="min", values="v", aggfunc="sum")
    fine = pd.Series({g: (960 if (r.loc[781:].fillna(0) > 0).sum() > 60 else 780) for g, r in vol.iterrows()})
    return p, fine
