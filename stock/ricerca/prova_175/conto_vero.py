"""Prova 175: il conto con azioni intere (interessi compresi: meta' conto a leva 1, zero a leva 2). Uso: python3 -m stock.ricerca.prova_175.conto_vero [T5|AT]"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_175 import prova as T
Q = T.Q


def conto(Z, S, K, L, n, prestito=Q.PRESTITO, extra=0.0):
    cal = pd.DatetimeIndex(np.sort(Z.g.unique())); c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0); fetta = K * L / 2 / n
    z = Z[Z.P1 * 1.01 <= fetta]; f = Q.posizioni(z, S.reindex(z.index), n); q = np.floor(fetta / (f.P1 * 1.01)); r = f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, prestito / 360 * f.giorni, 0) - 2 * extra; v = q * f.ch
    return (v * r).groupby(f.g).sum().reindex(cal).fillna(0) / K + c * (.5 if L == 1 else 0.0), v.groupby(f.g).sum().mean() / K


if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else "T5"; pd.set_option("display.width", 240, "display.max_columns", 30); R = {}
    for et in ("sviluppo", "chiuso"):
        Z = T.unisci(et); w = Z.drop_duplicates("g").set_index("g").spy_cc.dropna(); s = Q.riga(w); s["annuo"] = 100 * ((1 + w).prod() ** (252 / len(w)) - 1); R[(et, "SPY")] = s
        for K in (1e4, 2.5e4, 1e5):
            for L in (1, 2):
                for n in (10, 25):
                    x, i = conto(Z, Z[k], K, L, n); d = Q.riga(x); d["annuo"] = 100 * ((1 + x).prod() ** (252 / len(x)) - 1); R[(et, f"{K/1e3:g} mila $ leva {L} {n}/lato")] = {**d, "investito": i}
        x, _ = conto(Z, Z[k], 1e4, 2, 25, prestito=0.0); R[(et, "10 mila leva 2, senza costo di prestito")] = {**Q.riga(x), "annuo": 100 * ((1 + x).prod() ** (252 / len(x)) - 1)}
        x, _ = conto(Z, Z[k], 1e4, 2, 25, extra=1e-4); R[(et, "10 mila leva 2, +1 pb per lato")] = {**Q.riga(x), "annuo": 100 * ((1 + x).prod() ** (252 / len(x)) - 1)}
    R = pd.DataFrame(R).T; R.to_csv(Path(__file__).with_name("risultati") / f"conto_vero_{k}.csv"); print("rendimento composto, interessi compresi"); print(R.drop(columns=["senza10"]).round(2).to_string())
