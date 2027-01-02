"""Prova 081, settimo giro: fine mese in dettaglio. Profilo giorno per giorno, valuta per valuta, misura della borsa (segno, grandezza, mese intero o ultimi giorni, paese), trimestri."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, EM, VAL, CAL, prezzi
def t(x): x = pd.Series(x).dropna(); return x.mean() / x.std() * np.sqrt(len(x)) if len(x) > 5 else 0
mese = pd.Series(CAL.to_period("M"), index=CAL); a = mese.groupby(mese).cumcount(ascending=False).to_numpy(); ult = np.where(a == 0)[0]; ult = ult[:-1]
P = prezzi(11).reindex(CAL); U = -P[G10].mean(axis=1) * 1e4; spx = sg.materie("SPXUSD", 11).reindex(CAL); B = sg.borse().reindex(CAL)
inizio = {j: (ult[i - 1] if i else 0) for i, j in enumerate(ult)}                 # ultimo giorno del mese prima
def borsa(s, j, k): return s.iloc[j + k] - s.iloc[inizio[j]]
print("profilo di un giorno (11:10 -> 11:10), segno della borsa USA del mese fino a quel giorno (dopo la fine: fino all'ultimo giorno)")
R = []
for k in range(-12, 10):
    x = [(U.iloc[j + k + 1] - U.iloc[j + k]) * -np.sign(borsa(spx, j, min(k, 0))) for j in ult if j + k + 1 < len(CAL) and j + k >= inizio[j]]
    R.append({"k": k, "media": np.mean(x), "t": t(x)})
print(pd.DataFrame(R).set_index("k").T.round(2).to_string())
def op(k, k2, seg, serie=U, filtro=None):
    x = {CAL[j]: -(serie.iloc[j + k2] - serie.iloc[j + k]) * seg(j) for j in ult if j + k >= 0 and j + k2 < len(CAL) and (filtro is None or filtro(j))}; return pd.Series(x)
def stampa(n, x): print(f"{n:42s} n {len(x):3d} media {x.mean():6.1f} t {t(x):5.2f} | " + " ".join(f"{y}:{x[str(y)].sum():6.0f}" for y in range(2016, 2021)))
seg = lambda j: np.sign(borsa(spx, j, -2)); seg0 = lambda j: -np.sign(borsa(spx, j, 0))
for n, f in (("segno fino a -2", seg), ("segno fino a -5", lambda j: np.sign(borsa(spx, j, -5))), ("segno ultimi 5 g", lambda j: np.sign(spx.iloc[j - 2] - spx.iloc[max(j - 7, 0)])), ("segno 20 g", lambda j: np.sign(spx.iloc[j - 2] - spx.iloc[max(j - 22, 0)])),
             ("grandezza /2% max2", lambda j: np.clip(borsa(spx, j, -2) / .02, -2, 2)), ("solo se >1%", lambda j: np.sign(borsa(spx, j, -2)) * (abs(borsa(spx, j, -2)) > .01)), ("solo se >2%", lambda j: np.sign(borsa(spx, j, -2)) * (abs(borsa(spx, j, -2)) > .02)),
             ("USA meno Europa", lambda j: np.sign(borsa(spx, j, -2) - borsa(B["EUR"], j, -2))), ("sempre", lambda j: 1.0)):
    stampa("prima " + n, op(-2, 0, f))
for n, f in (("segno fino a 0", seg0), ("segno fino a -2", lambda j: -seg(j)), ("grandezza", lambda j: -np.clip(borsa(spx, j, 0) / .02, -2, 2)), ("solo se >1%", lambda j: -np.sign(borsa(spx, j, 0)) * (abs(borsa(spx, j, 0)) > .01)), ("solo se >2%", lambda j: -np.sign(borsa(spx, j, 0)) * (abs(borsa(spx, j, 0)) > .02)), ("sempre", lambda j: -1.0),
             ("contro il movimento del dollaro -2..0", lambda j: np.sign(U.iloc[j] - U.iloc[j - 2])), ("contro il movimento del dollaro -4..0", lambda j: np.sign(U.iloc[j] - U.iloc[j - 4]))):
    for k2 in (1, 2, 3, 4, 5, 7): stampa(f"dopo a +{k2} {n}", op(0, k2, f))
print("trimestre"); tri = lambda j: CAL[j].month % 3 == 0
stampa("prima trimestre", op(-2, 0, seg, filtro=tri)); stampa("prima altri", op(-2, 0, seg, filtro=lambda j: not tri(j))); stampa("dopo2 trimestre", op(0, 2, seg0, filtro=tri)); stampa("dopo2 altri", op(0, 2, seg0, filtro=lambda j: not tri(j)))
for v in VAL: stampa(f"{v} prima", op(-2, 0, seg, -P[v] * 1e4)); stampa(f"{v} dopo2", op(0, 2, seg0, -P[v] * 1e4))
