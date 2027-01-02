"""Le offerte dicono quali movimenti tornano indietro? Ritorno della sera (15-19 di New York) e ritorno del cambio di Londra, divisi per terzi di ogni misura delle offerte nella stessa finestra."""
from __future__ import annotations
import sys
import numpy as np, pandas as pd
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_084.base import TMP, riassunto
from forex.ricerca.prova_084.esplora2 import G
from forex.ricerca.prova_084.esplora4 import idx, prendi, E, C, D, S, GG, ANNI


def misure(nome, ia, i0):
    """Misure delle offerte fra due istanti, ciascuna contro le stesse ore dei 60 giorni prima."""
    r = riassunto(nome, G, range(2016, 2021)); ok = np.isfinite(ia) & np.isfinite(i0); a, b = (np.where(ok, x, 0).astype(int) for x in (ia, i0)); cs = {c: r[c].fillna(0).cumsum().to_numpy() for c in ("n", "fl", "sud", "sqn", "qan", "qvn", "dmn", "mosse")}
    d = {c: np.where(ok, v[b] - v[a], np.nan) for c, v in cs.items()}; lm = np.log(r["mid"].ffill().to_numpy()); mv = np.where(ok, lm[b] - lm[a], np.nan); f = lambda x: pd.Series(x).pipe(lambda s: (s - s.shift(1).rolling(60, min_periods=20).mean()) / s.shift(1).rolling(60, min_periods=20).std()).to_numpy()
    u = lambda x: pd.Series(x).pipe(lambda s: s / np.sqrt((s.shift(1) ** 2).rolling(60, min_periods=20).mean())).to_numpy(); n = np.maximum(d["n"], 1)
    o = {"attivita": f(np.log(n)), "differenza": f(d["dmn"] / n), "profondita": f(np.log((d["qan"] + d["qvn"]) / n)), "squilibrio": f(d["sqn"] / n), "flusso": u(d["fl"]), "cambi": u(d["sud"]), "mossa": u(mv)}
    o["efficienza"] = f(np.abs(mv) / np.maximum(d["mosse"], 1)); return o


if __name__ == "__main__":
    H8 = PRINCIPALI + INCROCI; nomi = sys.argv[1].split(",")
    casi = {"sera 15-19, 20 ore": (idx(15, -1), idx(19), 240), "sera 15-19, 44 ore": (idx(15, -1), idx(19), 528), "Londra 10-11, 4 ore": (idx(10), idx(11), 48), "Londra 10-11, 24 ore": (idx(10), idx(11), 288)}
    for k, (ia, i0, h) in casi.items():
        for gr in ("EUR", "GBP", "JPY", "tutte"):
            cc = [c for c in H8 if gr in c] if gr != "tutte" else H8; J = [TUTTE.index(c) for c in cc]; i1 = np.minimum(i0 + h, len(G) - 1)
            r = prendi(C, i0, J) - prendi(C, ia, J); z = r / np.sqrt(pd.DataFrame(r ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy()); z = np.clip(z, -3, 3); y = np.clip(prendi(E, i1, J) - prendi(E, i0, J), -.03, .03); p = np.nansum(-z * y, 1) * 1e4; w = np.nansum(np.abs(z), 1)
            out = {}
            for nome in nomi:
                for mi, v in misure(nome, ia, i0).items():
                    if mi in ("squilibrio", "flusso", "cambi", "mossa"): v = np.abs(v)
                    q = pd.Series(v).rolling(250, min_periods=60).rank(pct=True).to_numpy(); b = [q <= 1 / 3, (q > 1 / 3) & (q <= 2 / 3), q > 2 / 3]; m = [p[x].sum() / w[x].sum() for x in b]
                    A, B = p[b[2]], p[b[0]]; t = (A.mean() - B.mean()) / np.sqrt(A.var() / len(A) + B.var() / len(B)); out[nome[:3] + " " + mi] = "/".join(f"{x:.1f}" for x in m) + f" ({t:.1f})"
            print(k, gr, "media", round(p.sum() / w.sum(), 2)); print("   ", out)
