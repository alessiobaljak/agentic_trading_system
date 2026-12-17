"""Trova, per ogni prova del gruppo, la serie fissata in CHIUSO_TUTTE.md: quella con lo Sharpe più alto oltre i contanti sul 2016-2024
(stessa convenzione di ELENCO_PROVE.md: tipo E = serie già oltre i contanti, C0 = serie meno contanti). Solo dati fino al 2024. Scrive il risultato in
ricerca/chiuso_serie_scelte_a.json con Sharpe, annuo, discesa, giorni in guadagno da confrontare con la tabella."""
import json
import math
import sys

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import DATI  # noqa
from pathlib import Path

R = Path(__file__).parent
PROVE = sys.argv[1:] or ["016", "017", "018->039", "019", "020", "021->039", "022", "023", "026", "027", "028", "029"]
u = pd.read_csv(R / "prova_076/universo.csv", dtype=str)
out = {}
for p in PROVE:
    r = u[u.prova == p]
    best = None
    for f, g in r.groupby("file", sort=False):
        d = pd.read_csv(R / f, index_col=0)
        d.index = pd.to_datetime(d.index)
        d = vault.taglia(d)
        d = d[d.index >= '2016-01-01']
        c = contanti_giornalieri(d.index)
        for _, row in g.iterrows():
            x = pd.to_numeric(d[row["colonna"]], errors="coerce").dropna()
            cc = c.reindex(x.index)
            ecc, conto = (x, x + cc) if row["tipo"] == "E" else (x - cc, x)
            sd = ecc.std(ddof=1)
            sh = float(ecc.mean() / sd * math.sqrt(252)) if sd > 0 else -9
            if best is None or sh > best["sharpe"]:
                eq = (1 + conto).cumprod()
                nz = ecc[ecc != 0]
                best = {"file": f, "colonna": row["colonna"], "tipo": row["tipo"], "sharpe": sh, "annuo": float(eq.iloc[-1] ** (252 / len(x)) - 1),
                        "discesa": float((eq / eq.cummax() - 1).min()), "giorni_in_guadagno": float((nz > 0).mean()), "giorni": len(x),
                        "primo": str(x.index[0].date())}
    out[p] = best
    print(p, best["colonna"][:90], "|", best["tipo"], "sharpe %.2f annuo %.1f%% dd %.1f%% gg+ %.1f%%" % (best["sharpe"], best["annuo"] * 100, best["discesa"] * 100, best["giorni_in_guadagno"] * 100))
(R / "chiuso_serie_scelte_a.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
