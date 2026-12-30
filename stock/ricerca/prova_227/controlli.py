"""Prova 227: controlli dei dati prima di ogni rendimento (coperture e coerenza, niente rendimenti).   python3 -m stock.ricerca.prova_227.controlli"""
from __future__ import annotations

import glob

import numpy as np
import pandas as pd

from stock.ricerca.prova_227 import comune as C
from stock.ricerca.prova_227.scarica_prezzi import CART, chiave


def prezzi() -> dict:
    d = pd.concat([pd.read_parquet(f) for f in glob.glob(str(CART / "*.parquet"))]).drop_duplicates(["chiave", "g"])
    return {k: v.set_index("g").sort_index() for k, v in d.groupby("chiave")}


if __name__ == "__main__":
    P, T, R = prezzi(), C.tavola(), C.ribilanci().set_index("segnale")
    righe = []
    for r in T.itertuples():
        x = P.get(chiave(r.sim, r.asof)); e, s = R.at[r.g, "entrata"], R.at[r.g, "scadenza"]
        ok = lambda g: x is not None and g in x.index and x.ch.get(g, np.nan) > 0
        righe.append((r.g, r.sim, r.asof, ok(e), ok(s), x is not None and e in x.index and x.raw.get(e, np.nan) > 0))
    q = pd.DataFrame(righe, columns=["g", "sim", "asof", "entrata", "uscita", "barra"])
    print("membri-ribilancio", len(q), "con asta all'entrata %.4f" % q.entrata.mean(), "all'uscita %.4f" % q.uscita.mean(), "barra grezza %.4f" % q.barra.mean())
    print("per anno (entrata):", q.groupby(q.g.dt.year).entrata.mean().round(3).to_dict())
    v = q[~q.entrata]; print("senza asta all'entrata, simboli:", v.sim.nunique(), v.sim.value_counts().head(25).to_dict())
    A = pd.concat([x.assign(k=k) for k, x in P.items()]); z = (A.ch / A.raw - 1).abs().dropna(); print("asta contro barra grezza: oltre 1% nel %.4f, oltre 5%% nel %.5f dei giorni" % ((z > .01).mean(), (z > .05).mean()) if False else "asta/barra oltre 1%%: %.4f  oltre 5%%: %.5f" % ((z > .01).mean(), (z > .05).mean()))
