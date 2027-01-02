"""Il voto medio per minuto del giorno (ultimi N giorni) al posto del voto di oggi; orologi fissi sulle cinque e sette valute; quale ora pesa."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *
from forex.ricerca.prova_084.esplora2 import GIORNO

SL = np.asarray((loc.hour * 60 + loc.minute - 1020) % 1440) // 5


def medio(v, n):
    t = pd.DataFrame({"v": v, "s": SL, "g": GIORNO}).pivot_table(index="g", columns="s", values="v"); m = t.rolling(n, min_periods=5).mean().shift(1); i = pd.DatetimeIndex(GIORNO); r, c = m.index.get_indexer(i), m.columns.get_indexer(SL); return np.where((r >= 0) & (c >= 0), m.to_numpy()[r, c], np.nan)


if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); v = comp("EURUSD"); f = lambda n, w, o=72: (scrivi(n + ", 5", b5.conto(segnale(b7, w, o)[:, COL], 1)), scrivi(n + ", 7", b7.conto(segnale(b7, w, o), 1))); f("voto di oggi", morb(v)); h = np.asarray(loc.hour + loc.minute / 60)
    for n in (10, 20, 60):
        m = medio(v, n); f(f"voto medio {n} giorni", morb(m)); f(f"voto medio {n} giorni, soglia .25", morb(m, .25)); f(f"metà oggi metà medio {n}", (np.nan_to_num(morb(v)) + np.nan_to_num(morb(m))) / 2)
    d = v - medio(v, 20); f("oggi meno liquido del solito (-.1), 15-21", (d < -.1) & (h >= 15) & (h < 21)); f("oggi più liquido del solito (+.1), 15-21", (d > .1) & (h >= 15) & (h < 21))
    for a, c in ((15, 19), (16, 19), (16.5, 19), (17, 19), (17, 20), (16, 20), (16, 21), (16.5, 20), (17, 21), (18, 21)): f(f"orologio {a}-{c}", (h >= a) & (h < c))
