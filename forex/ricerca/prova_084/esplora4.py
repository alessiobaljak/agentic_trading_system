"""Il ritorno dei movimenti della sera: finestra [inizio, entrata] di New York e uscita fissa; tutte le coppie principali e incroci. Netto delle spese vere (differenza all'ora dell'acquisto, scarti)."""
from __future__ import annotations
import numpy as np, pandas as pd
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_084.base import TMP, NY
from forex.ricerca.prova_084.esplora2 import G, E, GIORNO, loc

C, D, S = (np.load(TMP / f"{x}.npy") for x in "CDS"); H8 = PRINCIPALI + INCROCI
MIN = np.asarray(loc.hour * 60 + loc.minute); T = pd.DataFrame({"i": np.arange(len(G)), "g": GIORNO, "m": (MIN - 17 * 60) % 1440}).pivot_table(index="g", columns="m", values="i")
GG = T.index; ANNI = GG.year.to_numpy()


def idx(ora: float, piu: int = 0):
    """indice di griglia dell'ora di New York (17:00 = inizio del giorno di scambio); piu = giorni di scambio dopo."""
    c = int((ora * 60 - 17 * 60) % 1440); x = T[c].shift(-piu); return x.to_numpy()


def prendi(M, i, J):
    ok = np.isfinite(i); k = np.where(ok, i, 0).astype(int); x = M[k][:, J].astype(float); x[~ok] = np.nan; return x


def lordo_netto(pos, i0, i1, J, mult=1.0):
    """pos[giorno, coppia] in quote del conto: lordo e spese al giorno."""
    a, b = prendi(E, i0, J), prendi(E, i1, J); y = np.exp(b - a) - 1; da, db = prendi(D, i0, J), prendi(D, i1, J); sa, sb = prendi(S, i0, J), prendi(S, i1, J)
    va = np.isfinite(y) & np.isfinite(pos); p = np.where(va, pos, 0); g = np.where(va, p * y, 0); c = np.where(va, np.abs(p) * (np.where(p > 0, da, db) * mult + sa + sb), 0); return g, c


def riga(g, c):
    x = (g - c).sum(1); t = x.mean() / x.std() * np.sqrt(len(x)); return round(t, 2), *[round(100 * x[ANNI == a].sum(), 1) for a in range(2016, 2021)]


if __name__ == "__main__":
    J = [TUTTE.index(c) for c in H8]; out = []
    for ini in (10, 12, 14, 15, 16, 17):
        for en in (17.5, 18, 18.5, 19, 20, 21, 23, 1):
            if ((en - 17) % 24) + 0 <= ((ini - 17) % 24 if ini == 17 else -1): continue
            i0 = idx(en); ia = idx(ini, 0 if ini == 17 else -1)                 # le ore prima delle 17 appartengono al giorno di scambio prima
            r = prendi(C, i0, J) - prendi(C, ia, J); vol = np.sqrt(pd.DataFrame(r ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy()); z = r / vol
            for us in (23, 2, 4, 8, 11, 15, 16.5):
                if ((us - 17) % 24) <= ((en - 17) % 24): continue
                i1 = idx(us)
                for so in (0, 1, 1.5, 2, 2.5):
                    p = -np.sign(z) * (np.abs(z) > so); p = np.where(np.isfinite(z), p, 0); g, c = lordo_netto(p, i0, i1, J); n = np.abs(p).sum()
                    out.append((ini, en, us, so, n, 1e4 * g.sum() / n, 1e4 * c.sum() / n, *riga(g / 28, c / 28)))
    d = pd.DataFrame(out, columns=["ini", "entra", "esce", "soglia", "n", "lordo", "spesa", "t", *map(str, range(2016, 2021))]); d["netto"] = d.lordo - d.spesa; d.to_csv(TMP / "esplora4.csv", index=False)
    print(len(d)); print(d.sort_values("t", ascending=False).head(25).round(2).to_string(index=False)); print(d[(d.n > 1500)].sort_values("netto", ascending=False).head(12).round(2).to_string(index=False))
