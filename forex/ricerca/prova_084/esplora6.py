"""Il ritorno della notte: chi lo fa (coppia, anno, grandezza del movimento), quanto viene da pochi giorni, e che cosa aggiungono le offerte dell'euro-dollaro e del dollaro-yen."""
from __future__ import annotations
import numpy as np, pandas as pd
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI, SCANDINAVE, EMERGENTI
from forex.ricerca.prova_084.base import TMP, riassunto
from forex.ricerca.prova_084.esplora2 import G
from forex.ricerca.prova_084.esplora4 import idx, prendi, E, C, D, S, GG, ANNI


def caso(w, en, h, cc):
    J = [TUTTE.index(c) for c in cc]; i0 = idx(en); ia, i1 = i0 - 12 * w, np.minimum(i0 + 12 * h, len(G) - 1); ia = np.where(ia < 0, np.nan, ia)
    r = prendi(C, i0, J) - prendi(C, ia, J); vol = np.sqrt(pd.DataFrame(r ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy()); z = r / vol
    y = np.exp(prendi(E, i1, J) - prendi(E, i0, J)) - 1; p = -np.sign(z); cst = np.where(p > 0, prendi(D, i0, J), prendi(D, i1, J)) + prendi(S, i0, J) + prendi(S, i1, J)
    t = pd.DataFrame({"g": np.repeat(GG, len(J)), "anno": np.repeat(ANNI, len(J)), "c": np.tile(cc, len(GG)), "z": z.ravel(), "r": r.ravel(), "lordo": (p * y).ravel() * 1e4, "spesa": cst.ravel() * 1e4, "i0": np.repeat(i0, len(J)), "w": w, "en": en, "h": h})
    return t.dropna()


if __name__ == "__main__":
    H8 = PRINCIPALI + INCROCI
    for w, en, h in ((4, 19, 20), (4, 19, 48), (8, 23, 20), (12, 1, 12), (12, 3, 12), (8, 1, 24)):
        t = caso(w, en, h, H8); t["netto"] = t.lordo - t.spesa; a = t.z.abs(); f = pd.cut(a, [0, .5, 1, 1.5, 2, 2.5, 3, 4, 99]); print("finestra", w, "entra", en, "durata", h); print(t.groupby(f, observed=True).agg(n=("netto", "size"), lordo=("lordo", "mean"), med=("lordo", "median"), netto=("netto", "mean"), g=("g", "nunique")).round(1).T.to_string())
        q = t[a > 1.5]; gi = q.groupby("g").netto.sum().sort_values(); print("totale", round(gi.sum()), "senza i 5 giorni migliori", round(gi[:-5].sum()), "senza i 5 peggiori", round(gi[5:].sum()), [(str(x.date()), round(v)) for x, v in gi[-5:].items()])
        x = pd.concat([q.assign(v=q.c.str[:3]), q.assign(v=q.c.str[3:])]); print(x.pivot_table(index="v", columns="anno", values="netto", aggfunc="mean", margins=True).round(1).T.to_string())
