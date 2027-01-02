"""Prova 081, trentunesimo giro: le ricette nel conto vero con pesi, lentezze, soglie diverse."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.conto import riassunto
def una(nome, **k):
    s, d, G = rc.ricetta(1, **k); r = riassunto(s); return {"nome": nome, **{x: r[x] * 100 if x not in ("sharpe", "t", "mesi") else r[x] for x in r}, "vol": s.std() * 26 ** .5 * 1000 ** .5, "leva": d.leva.mean(), "max": d.leva_apertura.max(), "spese": (d.differenza + d.scarto).sum() * 20, "notti": (d.notte_pagata + d.notte_incassata).sum() * 20}
R = [una("mese 4", leva_mese=4, rischio=0), una("mese 4.8", leva_mese=4.8, rischio=0)]
for x in (.06, .08, .10): R.append(una(f"famiglie {x}", leva_mese=0, rischio=x)); R.append(una(f"mese 4 famiglie {x}", leva_mese=4, rischio=x))
for l in (4, 15): R.append(una(f"famiglie .08 liscio {l}", leva_mese=0, rischio=.08, famiglie={"lisciato": l}))
for so in (.01, .1, .2): R.append(una(f"famiglie .08 soglia {so}", leva_mese=0, rischio=.08, soglia=so))
for p in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (0, 1, 1), (1, 0, 1)): R.append(una(f"famiglie .08 pesi {p}", leva_mese=0, rischio=.08, famiglie={"pesi": p}))
for l in (3, 5): R.append(una(f"mese {l} famiglie .08", leva_mese=l, rischio=.08))
print(pd.DataFrame(R).set_index("nome").round(2).to_string())
