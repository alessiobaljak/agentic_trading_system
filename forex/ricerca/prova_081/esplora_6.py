"""Prova 081, sesto giro: il dollaro negli ultimi giorni del mese secondo la borsa americana del mese, ora per ora e anno per anno."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, EM, VAL, CAL, prezzi
def t(x): x = x.dropna(); return x.mean() / x.std() * np.sqrt(len(x)) if len(x) > 5 else 0
OR = [3, 7, 9, 11, 13, 15]; P = {h: prezzi(h).reindex(CAL) for h in OR}; spx = {h: sg.materie("SPXUSD", h).reindex(CAL) for h in OR}
mese = pd.Series(CAL.to_period("M"), index=CAL); a = mese.groupby(mese).cumcount(ascending=False).to_numpy(); U = {h: -P[h][G10].mean(axis=1) * 1e4 for h in OR}; E = {h: -P[h][[c for c in EM if c != "TRY"]].mean(axis=1) * 1e4 for h in OR}
prima = {h: spx[h].groupby(mese).transform("first") for h in OR}
# percorso medio del dollaro dal giorno -6 al giorno +3, a passi
ult = np.where(a == 0)[0][:-1]
for nome, B in (("dollaro contro dieci", U), ("dollaro contro emergenti", E)):
    righe = {}
    for k in range(-7, 4):
        for i, h in enumerate(OR):
            h2, dk = (OR[i + 1], 0) if i + 1 < len(OR) else (OR[0], 1); x = []
            for j in ult:
                if j + k + dk >= len(CAL) or j + k < 0: continue
                x.append((CAL[j], B[h2].iloc[j + k + dk] - B[h].iloc[j + k], np.sign(spx[11].iloc[max(j - 3, 0)] - prima[11].iloc[max(j - 3, 0)])))
            x = pd.DataFrame(x, columns=["g", "r", "s"]).set_index("g"); righe[(k, h)] = {"media": x.r.mean(), "t": t(x.r), "t se borsa": t(-x.r * x.s), "media se borsa": (-x.r * x.s).mean()}
    d = pd.DataFrame(righe).T; print(nome); print(d.unstack().round(1)[["t", "t se borsa", "media se borsa"]].to_string())
# l'operazione intera: entrata giorno k ora h, uscita giorno k2 ora h2
R = []
for nome, B in (("dieci", U), ("emergenti", E)):
    for k, h, k2, h2 in [(-3, 11, 0, 11), (-3, 15, 0, 11), (-2, 11, 0, 11), (-2, 15, 0, 11), (-2, 7, 0, 11), (-1, 3, 0, 11), (-1, 11, 0, 11), (-1, 15, 0, 11), (-2, 11, 0, 7), (-2, 11, 0, 15), (0, 11, 2, 11), (0, 11, 4, 11)]:
        x = pd.DataFrame([(CAL[j], B[h2].iloc[j + k2] - B[h].iloc[j + k], spx[h].iloc[j + k] - prima[h].iloc[j + k]) for j in ult if j + k >= 0 and j + k2 < len(CAL)], columns=["g", "r", "b"]).set_index("g")
        r = -x.r * np.sign(x.b); R.append({"gruppo": nome, "da": f"{k} {h}", "a": f"{k2} {h2}", "senza borsa t": t(-x.r), "t": t(r), "media": r.mean(), **{y: r[str(y)].sum() for y in range(2016, 2021)}, "corr": np.corrcoef(-x.r, x.b)[0, 1]})
print(pd.DataFrame(R).round(2).to_string())
