"""Prova 173: il giorno fra azioni alle aste, al contrario del salto (REGOLE.md). Uso: python3 -m stock.ricerca.prova_173.prova tabella|conto [sviluppo|chiuso]"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.vault import PeriodoChiuso, aperta
from stock.ricerca.prova_170.prova import posto, SEC
from stock.ricerca.prova_171.prova import riga
from stock.ricerca.prova_172 import prova as Q
RIS = Path(__file__).with_name("risultati"); DATI = Q.DATI


def tabella(et="sviluppo"):
    if et != "sviluppo" and not aperta(173): raise PeriodoChiuso("173 non aperta")
    P, spy, elig, scambi, A, P1 = Q.dati(et); R, N = [], []
    for f in sorted(glob.glob(str(DATI / "p168" / "*.parquet"))):
        g = pd.Timestamp(Path(f).stem)
        if (g > pd.Timestamp("2024-12-31")) != (et != "sviluppo"): continue
        d = pd.read_parquet(f, columns=["sim", "min", "vw", "v"]); d = d[d["min"] <= 567]; d["pv"] = d.vw.astype(float) * d.v; x = d.groupby("sim")[["pv", "v"]].sum(); R.append((x.pv / x.v).rename(g))
    P0 = pd.DataFrame(R).reindex(index=elig.index, columns=elig.columns); ap, ch, no = A["ap"], A["ch"], A["notte"]; salto = P0 * A["k"] / ch.shift(1) - 1; m = lambda n: no.shift(1).rolling(n, min_periods=int(np.ceil(.9 * n))).mean()
    ok = elig.shift(1, fill_value=False) & P0.notna() & ap.notna() & ch.notna() & (salto.abs() < .5) & m(252).notna(); T = {"salto": posto(-salto, ok), "n63": posto(-m(63), ok), "n252": posto(-m(252), ok), "y": ch / ap - 1, "P0": P0, "giu": salto}
    D = {k: v.where(ok).stack() for k, v in T.items()}; ix = D["salto"].index; Z = pd.DataFrame({k: v.reindex(ix) for k, v in D.items()}).reset_index(); Z.columns = ["g", "sim"] + list(Z.columns[2:]); Z["spy_g"] = Z.g.map(spy["Close"] / spy["Open"] - 1)
    if et != "sviluppo": Z = Z[Z.g >= "2025-01-01"]
    Z.to_parquet(DATI / f"p173_{et}.parquet"); print(Z.shape, "titoli al giorno", round(len(Z) / Z.g.nunique()))


def rend(Z, S, n, extra=0.0):
    z = Z.assign(S=S); z = z[z.groupby("g").S.transform("size") >= 2 * n + 20]; k = z.groupby("g").S.rank(ascending=False, method="first"); v = z.S.where(~(z.giu < Q.SSR)); c = v.groupby(z.g).rank(ascending=True, method="first"); z = z.assign(lato=np.where(k <= n, 1, np.where(c <= n, -1, 0))); f = z[z.lato != 0]
    r = f.lato * f.y.clip(-.6, 1.5) - SEC - 2 * extra; L, C = (r[f.lato == s].groupby(f.g).sum() / n for s in (1, -1)); return .5 * (L + C)


def conto(et="sviluppo"):
    pd.set_option("display.width", 240, "display.max_columns", 20); Z = pd.read_parquet(DATI / f"p173_{et}.parquet"); R, S = {}, {}
    for k, s in {"G1": Z.salto, "G2": Z.salto + Z.n63, "G3": Z.salto + Z.n63 + Z.n252}.items():
        for n in (25, 50): x = rend(Z, s, n); R[f"{k}|{n}"] = riga(x); S[f"{k}|{n}"] = x; print(k, n, (100 * x.groupby(x.index.year).sum()).round(1).to_dict())
    for e in (1e-4, 2e-4): R[f"G2|25 +{1e4*e:g}pb"] = riga(rend(Z, Z.salto + Z.n63, 25, e))
    R = pd.DataFrame(R).T; R.to_csv(RIS / f"varianti_{et}.csv"); pd.DataFrame(S).to_csv(RIS / f"serie_{et}.csv"); print(R.round(2).to_string())


if __name__ == "__main__": {"tabella": tabella, "conto": conto}[sys.argv[1]](*sys.argv[2:])
