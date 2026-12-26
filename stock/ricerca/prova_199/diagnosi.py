"""Prova 199, controllo dopo i risultati: dove se ne va il guadagno dopo l'asta d'apertura. Uso: python3 -m stock.ricerca.prova_199.diagnosi"""
import numpy as np, pandas as pd
from stock.ricerca.prova_199 import prova as P

MIN = (570, 571, 572, 575, 580, 585, 600, 630, 690, 780, 958)
for et in ("sviluppo", "chiuso"):
    f, B, ap, sec = P.notti(et); R = np.full((len(f), len(MIN)), np.nan)
    for i, b in enumerate(B):
        if b is None: continue
        k = np.searchsorted(b[:, 0], MIN, side="right") - 1; R[i] = np.where(k >= 0, b[np.maximum(k, 0), 4] / ap[i] - 1, np.nan)
    d = pd.DataFrame(R * f.lato.to_numpy()[:, None], columns=[f"{m//60}:{m%60:02d}" for m in MIN]); d["g"] = f.g.to_numpy(); d["lato"] = f.lato.to_numpy(); n = d.groupby("g").mean(numeric_only=True); c = [x for x in d if x not in ("g", "lato")]
    print(et, "\nmedia %, nel verso della posizione (prezzo medio del minuto contro asta d'apertura)"); print(pd.DataFrame({"media": 100 * d[c].mean(), "errore": 100 * n[c].sem(), "mediana": 100 * d[c].median(), "comprati": 100 * d[d.lato > 0][c].mean(), "venduti": 100 * d[d.lato < 0][c].mean(), "taglio 1%": 100 * d[c].clip(d[c].quantile(.01), d[c].quantile(.99), axis=1).mean()}).round(3).to_string())
    y = f.y.fillna(0).to_numpy() * f.lato; print("guadagno della notte all'asta, media %:", round(100 * y.mean(), 3), "| legame fra notte e primo quarto d'ora:", round(float(np.corrcoef(y, d["9:45"].fillna(0))[0, 1]), 3)); q = pd.qcut(y, 5, labels=False, duplicates="drop"); print("9:45 per quinto del guadagno di notte:", (100 * d["9:45"].groupby(q).mean()).round(3).to_dict())
