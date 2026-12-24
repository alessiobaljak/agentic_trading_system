"""La V2 decisa alle 15:45 con i soli prezzi in diretta gratuiti (borsa IEX) anche per le mosse a 15 e 30 minuti, sul 2025-2026 gia' letto. Serve a sapere se si puo' eseguire, non a scegliere. Uso: python3 -m stock.ricerca.prova_176.iex_v2"""
import glob
from pathlib import Path
import joblib
import numpy as np, pandas as pd
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.prova_176 import insieme as I
from stock.ricerca.prova_176.prova import finestre
DATI = Q.DATI


def gruppo(file, n):
    Z = pd.read_parquet(DATI / file); Z = Z[Z.g >= "2025-01-10"].reset_index(drop=True); P = []
    for g in Z.g.unique():
        f = DATI / "iex" / f"{n}_{pd.Timestamp(g):%Y-%m-%d}.parquet"
        if not f.exists(): continue
        d = pd.read_parquet(f).sort_values("m"); a = d[d.m >= 40].assign(pv=lambda x: x.vw * x.v).groupby("sim")[["pv", "v"]].sum(); p = (a.pv / a.v).reindex(d.sim.unique()); p = p.fillna(d.groupby("sim").vw.last()); P.append(pd.DataFrame({"g": g, "sim": p.index, "Pi": p.to_numpy()}))
    Z = Z.merge(pd.concat(P), on=["g", "sim"], how="left"); w = Z[Z.Pi.notna()].reset_index(drop=True); mi = pd.MultiIndex.from_frame(w[["g", "sim"]]); p = lambda x: x.groupby(w.g).rank(pct=True) - .5
    V = pd.concat([pd.read_parquet(f, columns=["sim", "g", "ap"]) for k in ("aste500", "aste500c", "aste1500", "aste1500c") for f in glob.glob(str(DATI / k / "*.parquet"))]); V = V[V.g >= "2025-01-01"].drop_duplicates(["g", "sim"]).set_index(["g", "sim"]).ap; q = finestre("quartic" if n == 175 else "quarti_1500c", {15: (28, 29, 1), 30: (13, 14, 1)})
    w["oggi"] = p(pd.Series(w.Pi.to_numpy() / V.reindex(mi).to_numpy() - 1)); w["giu"] = (1 + w.giu) * w.Pi / w.P1 - 1; w["giu_r"] = p(w.giu); w["prezzo"] = p(w.Pi)
    for k in (15, 30): w[f"q{k}"] = p(pd.Series(-(w.Pi.to_numpy() / q[k].stack().reindex(mi).to_numpy() - 1))).fillna(0)
    return Z, w


if __name__ == "__main__":
    A = [gruppo("p176_500_chiuso.parquet", 175), gruppo("p176_chiuso.parquet", 176)]; R, F = {}, {}
    for k, nome in ((0, "tutte le borse"), (1, "solo IEX, gratis")):
        Z = pd.concat([a[k] for a in A], ignore_index=True); Z["V2"] = 0.0
        for a in (2025, 2026): r = Z.g.dt.year == a; Z.loc[r, "V2"] = sum(m.predict(Z.loc[r, T.F].to_numpy("float32")) for m in joblib.load(DATI / "p176" / f"v2_{a}.joblib")) / 5
        Z.loc[Z.sim.isin(I.vietati()), "giu"] = -1.0; f = Q.posizioni(Z, Z.V2, 25); x = Q.rend(f, 25); F[nome] = f; R[nome] = {**Q.riga(x), **{str(y): round(100 * v, 1) for y, v in x.groupby(x.index.year).sum().items()}}
    a, b = (F[k].set_index(["g", "sim"]).lato for k in F); print("titoli uguali", round(100 * (a.reindex(b.index) == b).mean(), 1), "%"); R = pd.DataFrame(R).T; R.to_csv(Path(__file__).with_name("risultati") / "iex_v2_chiuso.csv"); print(R.drop(columns=["senza10"]).round(2).to_string())
