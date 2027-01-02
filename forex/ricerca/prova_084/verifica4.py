"""Segnale e guadagno con i prezzi di mezzo dell'intermediario svizzero per euro, sterlina e yen; anni separati di voto contro orologio sulle stesse cinque valute; quando arriva il guadagno."""
import numpy as np, pandas as pd
from forex.ricerca import offerte
from forex.ricerca.prova_084.casa1 import *

if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); w = np.nan_to_num(tre_voti()); h = np.asarray(loc.hour + loc.minute / 60); z = (segnale(b7, w, 48) + segnale(b7, w, 72)) / 2; scrivi("ricetta 2, prezzi nostri", b5.conto(z[:, COL], 1)); old = b7.DR.copy()
    for c, i, s in (("EURUSD", 0, 1), ("GBPUSD", 1, 1), ("USDJPY", 4, -1)): m = np.log(off(c)["mid"]).to_numpy(); b7.DR[:, i] = np.clip(np.nan_to_num(np.diff(m, prepend=np.nan)), -.03, .03) * s
    zs = (segnale(b7, w, 48) + segnale(b7, w, 72)) / 2; print("legame fra i punti, prezzi nostri e svizzeri (euro, sterlina, yen):", [round(float(np.corrcoef(z[60:, i], zs[60:, i])[0, 1]), 3) for i in (0, 1, 4)]); scrivi("ricetta 2, segnale dai prezzi svizzeri", b5.conto(zs[:, COL], 1)); b7.DR = old
    R = b5.R; g3 = []
    for c, s in (("EURUSD", 1), ("GBPUSD", 1), ("USDJPY", -1)): d = offerte.minuti(c); i = d.index.as_unit("ns").asi8; t = G[b5.k].as_unit("ns").asi8 + 60_000_000_000; q = np.minimum(np.searchsorted(i, t), len(i) - 1); m = np.log((d["c"].to_numpy()[q] + d["ac"].to_numpy()[q]) / 2); g3.append(np.r_[np.diff(m), 0] * s)
    Rn = R.copy(); Rn[:, [0, 1, 2]] = np.stack(g3, 1); b5.R = np.clip(Rn, -.1, .1); scrivi("ricetta 2, anche il guadagno dai prezzi svizzeri", b5.conto(zs[:, COL], 1)); b5.R = R
    J = b5.J; vol = b5.vol; ore = [19, 21, 23, 1, 3, 5, 7, 9, 11, 13, 15, 16.5]; tt = lambda x: f"{x.mean():.3f}/{x.mean() / x.std() * np.sqrt(len(x)):.1f}"; zz = z[:, COL]; print("quando arriva (rischio/t):", {f"{a}-{c}": tt(np.nan_to_num(zz * np.clip((prendi(E, idx(c), J) - prendi(E, idx(a), J)) * b5.seg / vol, -5, 5)).sum(1)[60:]) for a, c in zip(ore[:-1], ore[1:])})
    f = lambda n, pe: scrivi(n, b5.conto(((segnale(b7, pe, 48) + segnale(b7, pe, 72)) / 2)[:, COL], 1)); f("solo orologio 17-20, stesse 5 valute", ((h >= 17) & (h < 20)).astype(float)); e = comp("EURUSD"); f("17-20 con voto sotto la mediana di quelle ore", ((h >= 17) & (h < 20) & (e < np.nanmedian(e[(h >= 17) & (h < 20)]))).astype(float)); f("17-20 con voto sopra la mediana di quelle ore", ((h >= 17) & (h < 20) & (e >= np.nanmedian(e[(h >= 17) & (h < 20)]))).astype(float))
