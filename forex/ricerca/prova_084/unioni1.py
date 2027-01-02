"""Il segnale principale con altri pezzi: 15-17, movimento della borsa americana nelle ore di New York contro le valute di rischio."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_084.valute7 import *


def borsa(da=9.5, a=16, giorni=1):
    sp = ar.altri_minuti("SPXUSD")["c"]; s5 = np.log(sp).reindex(G, method="ffill").to_numpy(); i, j = idx(da, -1), idx(a, -1); o = np.isfinite(i) & np.isfinite(j); x = np.where(o, s5[np.where(o, j, 0).astype(int)] - s5[np.where(o, i, 0).astype(int)], 0); return pd.Series(x).rolling(giorni, min_periods=1).sum().to_numpy()


if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); w = morb(comp("EURUSD")); base = segnale(b7, w); h = np.asarray(loc.hour); f = lambda n, z, **k: scrivi(n, b5.conto(z[:, COL], 1, **k)); f7 = lambda n, z, **k: scrivi(n, b7.conto(z, 1, **k)); f("base 5", base); f7("base 7", base)
    for o in (24, 48, 72): p = segnale(b7, (h >= 15) & (h < 17), o); f(f"solo 15-17 {o}h, 5", p); f7(f"solo 15-17 {o}h, 7", p); f(f"base + .5 (15-17 {o}h)", base + .5 * p); f7(f"base + .5 (15-17 {o}h), 7", base + .5 * p)
    p72 = segnale(b7, (h >= 15) & (h < 17), 72)
    for g in (1, 2, 3, 5):
        x = borsa(giorni=g); zb = b7.zeta(x[:, None]); 
        for nome, r in (("rischio", [0, 0, 1, 1, -1, -1, .5]), ("yen", [0, 0, 0, 0, -1, 0, 0]), ("tutte meno yen", [1, 1, 1, 1, -1, 0, 1])): z = -zb * np.array(r, float); f7(f"contro borsa {g}g {nome}, 7", z) if nome != "yen" else None; f(f"base + .5 contro borsa {g}g {nome}", base + .5 * z)
    z = -b7.zeta(borsa()[:, None]) * np.array([0, 0, 1, 1, -1, -1, .5]); f("base + .5 sera + .5 borsa", base + .5 * p72 + .5 * z); f7("base + .5 sera + .5 borsa, 7", base + .5 * p72 + .5 * z)
    bb = b7.DR.copy(); beta = None; lag = [np.roll(z, k, 0) for k in range(5)]; print("borsa: profilo", [round(float((lambda q: q.mean() / q.std() * np.sqrt(len(q)))((l * np.nan_to_num(np.clip(b7.R / b7.vol, -5, 5))).sum(1)[60:])), 1) for l in lag])
