"""Primo sguardo: quanto spiegano le offerte, per finestra e durata, su un mercato solo. Stampa il guadagno medio lordo (punti base) del quinto più alto meno il più basso, metà per lato."""
from __future__ import annotations
import sys
import numpy as np, pandas as pd
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_084.base import TMP, griglia, riassunto


def carica():
    g = pd.DatetimeIndex(np.load(TMP / "g.npy")); return g, np.load(TMP / "E.npy"), np.load(TMP / "C.npy")


def segnali(r: pd.DataFrame, w: int) -> dict:
    """Finestre di w passi: somme mobili; ogni segnale diviso per la sua scala delle ultime 4 settimane."""
    s = lambda c: r[c].fillna(0).rolling(w, min_periods=w).sum()
    lm = np.log(r["mid"].ffill()); ret = lm - lm.shift(w); n = s("n"); out = {}
    out["prezzo"] = ret; out["flusso"] = s("fl"); out["cambi"] = s("sud"); out["squilibrio"] = s("sqn") / n; out["flusso_rel"] = s("fl") / np.sqrt(s("qan") + 1)
    L = 5760 if w < 1440 else 5760 * 3
    z = {k: (v / v.rolling(L, min_periods=L // 2).std()) for k, v in out.items()}
    m = z["squilibrio"] - z["squilibrio"].rolling(L, min_periods=L // 2).mean(); z["squil_dev"] = m
    # flusso meno quello che il prezzo spiega (retta mobile)
    for a, b in (("flusso", "prezzo"), ("cambi", "prezzo"), ("squil_dev", "prezzo")):
        x, y = z[b], z[a]; be = (x * y).rolling(L, min_periods=L // 2).mean() / (x * x).rolling(L, min_periods=L // 2).mean(); z[a + "_netto"] = y - be.shift(1) * x
    return z


if __name__ == "__main__":
    g, E, C = carica(); nome, anni = sys.argv[1], [int(a) for a in sys.argv[2].split(",")]; bers = (sys.argv[3] if len(sys.argv) > 3 else nome).split(",")
    r = riassunto(nome, g, anni); yy = g.year.to_numpy(); dentro = np.isin(yy, anni)
    for ber in bers:
        e = E[:, TUTTE.index(ber)]; righe = []
        for w in (1, 3, 12, 48, 288, 1440):
            z = segnali(r, w)
            for h in (1, 3, 12, 48, 288, 1440):
                f = np.full(len(e), np.nan); f[:-h] = e[h:] - e[:-h]; f = np.clip(f, -.05, .05)
                for k, v in z.items():
                    v = v.to_numpy(); ok = dentro & np.isfinite(v) & np.isfinite(f); pos = np.clip(v, -2, 2) * ok; ff = np.where(ok, f, 0)
                    b = [1e4 * (pos[yy == a] * ff[yy == a]).sum() / np.abs(pos[yy == a]).sum() for a in anni]
                    pn = pos * ff / h; gg = pd.Series(pn).groupby(np.arange(len(pn)) // 288).sum(); t = gg.mean() / gg.std() * np.sqrt(len(gg) / max(1, h / 288))
                    righe.append((w * 5, h * 5, k, round(1e4 * (pos * ff).sum() / np.abs(pos).sum(), 3), round(t, 1), *np.round(b, 2)))
        d = pd.DataFrame(righe, columns=["finestra", "durata", "segnale", "pb", "t", *map(str, anni)]); print(nome, "->", ber); print(d[d.t.abs() > 2.5].sort_values("t", key=abs, ascending=False).head(30).to_string(index=False))
