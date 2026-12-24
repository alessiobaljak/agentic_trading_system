"""V2 della 176 sul conto: azioni intere, soli corti possibili, interessi su meta' conto a leva 1 e zero da leva 2 in su. Uso: python3 -m stock.ricerca.prova_176.conto_vero"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176 import insieme as I
RIS = Path(__file__).with_name("risultati")


def tavola(et):
    Z = I.leggi_v2(et); P = pd.concat([pd.read_parquet(Q.DATI / f, columns=["g", "sim", "P1", "ch"]) for f in (f"p176_500_{et}.parquet", f"p176_{et}.parquet")]).drop_duplicates(["g", "sim"]); Z = Z.merge(P, on=["g", "sim"], how="left"); Z.loc[Z.sim.isin(I.vietati()), "giu"] = -1.0; return Z


def conto(Z, K, L, n, extra=0.0):
    cal = pd.DatetimeIndex(np.sort(Z.g.unique())); c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0); fetta = K * L / 2 / n; z = Z[Z.P1 * 1.01 <= fetta]; f = Q.posizioni(z, z.V2, n); q = np.floor(fetta / (f.P1 * 1.01)); v = q * f.ch
    r = f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, Q.PRESTITO / 360 * f.giorni, 0) - 2 * extra; x = (v * r).groupby(f.g).sum().reindex(cal).fillna(0) / K + c * max(0.0, 1 - L / 2); return x, v.groupby(f.g).sum().mean() / K


def riga(x):
    d = Q.riga(x); d["annuo"] = 100 * ((1 + x).prod() ** (252 / len(x)) - 1); d.pop("senza10"); return d


if __name__ == "__main__":
    pd.set_option("display.width", 240, "display.max_columns", 30); R, S = {}, {}
    spy = pd.concat([pd.read_parquet(Q.DATI / f"p172_{e}.parquet", columns=["g", "spy_cc"]) for e in ("sviluppo", "chiuso")]).drop_duplicates("g").set_index("g").spy_cc
    for et in ("sviluppo", "chiuso"):
        Z = tavola(et); w = spy.reindex(np.sort(Z.g.unique())).dropna(); R[(et, "SPY tenuto")] = riga(w)
        for K in (1e4, 2.5e4, 1e5):
            for L, n in ((1, 10), (1, 25), (1.5, 25), (2, 25)):
                x, i = conto(Z, K, L, n); k = f"{K/1e3:g} mila $, leva {L}, {n} per lato"; R[(et, k)] = {**riga(x), "investito": i}; S[(et, k)] = x
        for e in (1e-4, 2e-4): x, _ = conto(Z, 1e4, 1, 25, e); R[(et, f"10 mila $, leva 1, 25, +{1e4*e:g} pb per lato")] = riga(x)
    R = pd.DataFrame(R).T; R.to_csv(RIS / "conto_vero_v2.csv"); pd.concat({k: v for k, v in S.items()}, axis=0).to_frame("rendimento").to_csv(RIS / "serie_conto_vero_v2.csv.gz"); print("rendimento composto sul conto, interessi compresi"); print(R.round(2).to_string())
