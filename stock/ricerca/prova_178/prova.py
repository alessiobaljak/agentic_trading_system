"""Prova 178 (REGOLE.md). Uso: python3 -m stock.ricerca.prova_178.prova [sviluppo|chiuso]"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_172 import prova as Q
RIS, DATI = Path(__file__).with_name("risultati"), Q.DATI


def leggi(et):
    out = []
    for n in (175, 176):
        Z = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / f"p{n}_{et}_20*.parquet")))], ignore_index=True)[["g", "sim", "T5"]]; X = pd.read_parquet(DATI / f"p{n}_{et}.parquet", columns=["g", "sim", "y", "nspy", "giorni", "osc_g"] + (["giu"])); out.append(Z.merge(X, on=["g", "sim"], how="inner"))
    return out


def serie(Z, n, pesi=False, tetto=None):
    z = Z[Z.osc_g <= tetto] if tetto else Z; f = Q.posizioni(z, z.T5, n); w = pd.Series(1.0, index=f.index)
    if pesi:
        w = 1 / f.osc_g.clip(lower=.004)
        for _ in range(3): m = w.groupby([f.g, f.lato]).transform("mean"); w = w.clip(m / 3, m * 3)
    w = w / w.groupby([f.g, f.lato]).transform("sum"); r = f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, Q.PRESTITO / 360 * f.giorni, 0); return .5 * (w * r).groupby(f.g).sum()


if __name__ == "__main__":
    et = sys.argv[1] if len(sys.argv) > 1 else "sviluppo"; pd.set_option("display.width", 240, "display.max_columns", 30); G, M = leggi(et); S = {}
    u = lambda *a, **k: (lambda x, y: ((x + y) / 2).dropna())(serie(G, *a, **k), serie(M, *a, **k)); S["P0 uguali"] = u(25); S["P1 inversi"] = u(25, pesi=True); S["P2 inversi 50"] = u(50, pesi=True); S["P3 senza i piu' mossi"] = u(25, tetto=.08); p = S["P1 inversi"]; h = pd.concat([G, M]).groupby("g").nspy.first().reindex(p.index).fillna(0)
    b = (p.rolling(60, min_periods=30).cov(h) / h.rolling(60, min_periods=30).var()).shift(1).fillna(0).clip(-1, 1); S["P4 inversi coperta"] = p - b * h - b.abs() * 2e-4; v = p.rolling(60, min_periods=30).std().shift(1); S["P5 inversi dosata"] = p * (v.expanding(60).median().shift(1) / v).clip(.5, 1).fillna(1)
    R = pd.DataFrame({k: {**Q.riga(x), **{str(a): round(100 * z, 1) for a, z in x.groupby(x.index.year).sum().items()}} for k, x in S.items()}).T; R.to_csv(RIS / f"varianti_{et}.csv"); pd.DataFrame(S).to_csv(RIS / f"serie_{et}.csv"); print(R.round(2).to_string())
