"""Misura descrittiva sul SOLO periodo di scelta (4 gennaio 2021 - 31 dicembre 2023): le monete vendute e comprate da G1,
con cio' che si sapeva a mezzanotte (rendimento dei 7 giorni prima, rendimento di ieri, agitazione dei 30 giorni) e quello che hanno fatto dopo.
Uso: python3 -m research.programma7.misure_g1.perdite_moneta_ex_ante   -> perdite_moneta_ex_ante_2021_2023.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent


def main() -> int:
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, ventiquattresima as vq
    from research.programma7 import centosettantaquattresima as f5, prima as pr
    ctx = f5.contesto()
    pan, ps = ctx["pan"], ctx["ps"]
    fine = int(sc.giorno(2024, 1, 1))
    giorni = np.arange(se.INIZIO, fine, dtype=np.int64)
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    sig = ot.sigma_30(pan, idx)
    W = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
    R = np.nan_to_num(sc.rendimenti(pan)[idx])
    O = pan["open"]
    with np.errstate(all="ignore"):
        r7 = O[idx] / O[idx - 7] - 1
        r1 = O[idx] / O[idx - 1] - 1
    mk = np.array([R[k][Ud[k]].mean() for k in range(len(idx))])
    righe = []
    for k in range(len(idx)):
        for j in np.flatnonzero(W[k]):
            righe.append((k, j, W[k, j], R[k, j], r7[k, j], r1[k, j], sig[k, j], mk[k]))
    d = pd.DataFrame(righe, columns=["k", "j", "w", "rend", "r7", "r1", "sig", "mkt"])
    d["lato"] = np.where(d.w < 0, "venduta", "comprata")
    d["contrib"] = d.w * d.rend
    d = d[np.isfinite(d.r7) & np.isfinite(d.r1)]
    out = {"righe": int(len(d))}
    for lato in ("venduta", "comprata"):
        q = d[d.lato == lato].copy()
        for col, nome in (("r7", "rendimento dei 7 giorni prima"), ("r1", "rendimento di ieri"), ("sig", "agitazione 30 giorni")):
            q["b"] = pd.qcut(q[col], 5, labels=False, duplicates="drop")
            t = q.groupby("b").apply(lambda g: pd.Series({"n": len(g), "soglia_media": g[col].mean(), "rend_medio_pct": g.rend.mean() * 100,
                                                       "rend_meno_mercato_pct": (g.rend - g.mkt).mean() * 100,
                                                       "contrib_totale_pt": g.contrib.sum() * 100, "peso_medio_pct": g.w.abs().mean() * 100,
                                                       "quota_rialzi_oltre_20pct": (g.rend > 0.2).mean() * 100}), include_groups=False)
            out[f"{lato}__{nome}"] = t.round(3).to_dict(orient="index")
    (QUI / "perdite_moneta_ex_ante_2021_2023.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for lato in ("venduta", "comprata"):
        for nome in ("rendimento dei 7 giorni prima", "rendimento di ieri", "agitazione 30 giorni"):
            t = out[f"{lato}__{nome}"]
            print(lato[:3], nome[:12], " | ".join(f"q{b}: {v['rend_meno_mercato_pct']:+.2f}% ({v['contrib_totale_pt']:+.0f}pt)" for b, v in t.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
