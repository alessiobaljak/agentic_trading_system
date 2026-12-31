"""Controlli dopo il calcolo: ricalcolo indipendente per formazione (senza spese), mosse estreme, uscite, correzioni sospette. Uso: python3 -m stock.ricerca.prova_310.controlli"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import sospetti
from stock.ricerca.prova_310.conto import Dati, scegli, P

QUI = Path(__file__).parent
D = Dati(); K = D.K
C, R = D.C, D.R
righe, mosse, uscite, sosp, scelti = [], [], [], [], []
entrate = [(a, K.get_loc(x.entrata.iloc[0])) for a, x in D.gruppi.items()]
for n, (a, t0) in enumerate(entrate):
    t1 = entrate[n + 1][1] if n + 1 < len(entrate) else len(K) - 1
    u = D.gruppi[a]; alte, basse = scegli(D, u, u.misura.to_numpy(), 0.9 * 10000 / 20)
    g = {}
    for lato, ids in (("alte", alte), ("basse", basse)):
        g[lato] = np.mean([C[t1, i] / C[t0, i] - 1 for i in ids])
        for i in ids:
            col = D.cols[i]; z = u[u.col == col].iloc[0]
            scelti.append(dict(anno=a, lato=lato, col=col, simbolo=z.simbolo, nome=z["name"], settore=z.settore, misura=z.misura))
            r = C[t0 + 1:t1 + 1, i] / C[t0:t1, i] - 1
            for k in np.nonzero(np.abs(r) > 0.4)[0]:
                mosse.append((col, lato, str(K[t0 + 1 + k].date()), round(float(r[k]), 2), round(float(R[t0 + 1 + k, i] / R[t0 + k, i] - 1), 2)))
            if t0 < D.ultimo[i] < t1:
                uscite.append((col, lato, str(K[D.ultimo[i]].date()), round(float(R[D.ultimo[i], i]), 2)))
            s = sospetti(pd.Series(C[t0:t1 + 1, i], index=K[t0:t1 + 1]), pd.Series(R[t0:t1 + 1, i], index=K[t0:t1 + 1]))
            sosp += [(col, lato, *y) for y in s]
    s0 = float(D.r_spy.iloc[t0 + 1:t1 + 1].add(1).prod() - 1)
    righe.append(dict(formazione=a, da=str(K[t0].date()), a=str(K[t1].date()), alte=g["alte"], basse=g["basse"], differenza=g["alte"] - g["basse"], spy=s0))
t = pd.DataFrame(righe); t.to_csv(QUI / "formazioni.csv", index=False)
S = pd.DataFrame(scelti); S.to_csv(QUI / "scelte.csv", index=False)
json.dump(dict(mosse_oltre_40=mosse, uscite=uscite, correzioni_sospette=sosp), open(QUI / "controlli.json", "w"), indent=1)
print(t.round(3).to_string(index=False))
print("media differenza per formazione", round(float(t.differenza.mean()), 4), "| mosse oltre 40%:", len(mosse), "| uscite", len(uscite), "| sospette", len(sosp))
print("settori alte", S[S.lato == "alte"].settore.value_counts().head(5).to_dict(), "| basse", S[S.lato == "basse"].settore.value_counts().head(5).to_dict())
for m in mosse[:40]:
    if abs(m[3] - m[4]) > 0.1:
        print("corretto e grezzo diversi:", m)
print("uscite", [(x[0], x[1][0], x[2]) for x in uscite])
