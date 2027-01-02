"""Le scosse: movimenti di 5-60 minuti grandi, divisi per come stanno le offerte (differenza, profondità, flusso, squilibrio) rispetto alla stessa ora dei giorni prima. Torna o continua? Lordo in punti base."""
import sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *
from forex.ricerca.prova_084.profilo2 import SL
from forex.ricerca.prova_084.esplora2 import GIORNO


def rel_ora(x, n=40):
    t = pd.DataFrame({"v": x, "s": SL, "g": GIORNO}).pivot_table(index="g", columns="s", values="v"); b = t.shift(1).rolling(n, min_periods=15); z = (t - b.mean()) / b.std(); return z.to_numpy()[z.index.get_indexer(pd.DatetimeIndex(GIORNO)), z.columns.get_indexer(SL)]


if __name__ == "__main__":
    h = np.asarray(loc.hour); yy = np.asarray(G.year); gio = np.asarray(GIORNO.asi8 if hasattr(GIORNO, "asi8") else pd.DatetimeIndex(GIORNO).asi8); righe = []
    for n in ("EURUSD", "GBPUSD", "USDJPY"):
        o = off(n); nn = o["n"].clip(lower=1); lm = np.log(o["mid"].ffill()).to_numpy(); e = E[:, TUTTE.index(n)]
        for w in (1, 3, 6, 12):
            s = lambda c: o[c].fillna(0).rolling(w).sum(); r = lm - np.roll(lm, w); z = r / np.sqrt(np.maximum(rel_var := pd.Series(r ** 2).rolling(288 * 20, min_periods=2000).mean().shift(1).to_numpy(), 1e-14)); mis = {"diff": rel_ora((s("dmn") / s("n").clip(lower=1)).to_numpy()), "prof": rel_ora(np.log((s("qan") + s("qvn")).clip(lower=1e-6) / s("n").clip(lower=1)).to_numpy()), "att": rel_ora(np.log(s("n").clip(lower=1)).to_numpy())}
            fl = s("fl").to_numpy(); fz = fl / np.sqrt(pd.Series(fl ** 2).rolling(288 * 20, min_periods=2000).mean().shift(1).to_numpy()); sq = (s("sqn") / s("n").clip(lower=1)).to_numpy(); mis["flusso concorde"] = np.sign(z) * fz; mis["squilibrio concorde"] = np.sign(z) * (sq - pd.Series(sq).rolling(288 * 20, min_periods=2000).mean().to_numpy()) / pd.Series(sq).rolling(288 * 20, min_periods=2000).std().to_numpy()
            base = (np.abs(z) > 3) & (h >= 2) & (h < 15)
            for du in (3, 12, 48, 288):
                y = np.full(len(e), np.nan); y[:-du] = e[du:] - e[:-du]; p = np.sign(z) * np.clip(y, -.03, .03) * 1e4
                for k, m in {"tutte": np.zeros(len(e))}.items() | mis.items() if False else [("tutte", None)] + list(mis.items()):
                    for lato in ((0,) if m is None else (1, -1)):
                        q = base & np.isfinite(p) & (True if m is None else (m * lato > 1)); 
                        if q.sum() < 200: continue
                        gg = pd.Series(p[q]).groupby(gio[q]).agg(["sum", "size"]); t = gg["sum"].mean() / gg["sum"].std() * np.sqrt(len(gg)) / np.sqrt(max(1, du / 288)); righe.append((n, w * 5, du * 5, k, lato, int(q.sum()), len(gg), round(p[q].mean(), 2), round(t, 1), *[round(p[q & (yy == a)].mean(), 1) for a in range(2016, 2021)]))
    d = pd.DataFrame(righe, columns=["coppia", "finestra", "durata", "offerte", "lato", "n", "giorni", "pb", "t", *map(str, range(2016, 2021))]); print(len(d), "|t|>2:", int((d.t.abs() > 2).sum()), "|t|>3:", int((d.t.abs() > 3).sum())); print(d.sort_values("t", key=abs, ascending=False).head(22).to_string(index=False)); print(d[d.giorni > 100].sort_values("pb", key=abs, ascending=False).head(12).to_string(index=False))
