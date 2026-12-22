"""Prova 140: una colonna aggiunta ripete un titolo vecchio su tutta la storia comune (anche con un altro simbolo)? Solo rese dei singoli titoli."""
import sys

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg, dati_comuni as dc
from stock.ricerca.prova_140 import comune as co

periodo = sys.argv[1]
if periodo == "chiuso":
    cg.attiva()
b, s = co.aggiunti(periodo)
u = co.universo(periodo, co.righe_mensili(s))
d = dc.giornalieri_universo(500)
C = d.pivot(index="ora", columns="simbolo", values="Close")
cal = C.index
n = b[b.col.isin(set(u[u.simbolo.str.contains("~")].simbolo))].pivot(index="data", columns="col", values="c_a").reindex(cal)
R = C.pct_change(fill_method=None).to_numpy(); Rn = n.pct_change(fill_method=None).to_numpy()
R = np.where(np.abs(R) < 0.003, np.nan, R)          # contano solo i giorni in cui il titolo si muove
mesi_u = {(c, m.to_period("M")) for m, c in zip(u.mese, u.simbolo)}
fuori = []
for i, c in enumerate(n.columns):
    x = Rn[:, i]
    ok = np.abs(x) >= 0.003
    diff = np.abs(R[ok] - x[ok][:, None])
    comuni = (~np.isnan(diff)).sum(0); uguali = (diff < 0.0005).sum(0)
    for j in np.flatnonzero((uguali >= 15) & (uguali >= 0.5 * np.maximum(comuni, 1))):
        giorni = cal[ok][diff[:, j] < 0.0005]
        mesi = sorted(set(giorni.to_period("M")))
        insieme = sum((c, m) in mesi_u and (C.columns[j], m) in mesi_u for m in mesi)
        fuori.append((c, C.columns[j], int(uguali[j]), int(comuni[j]), str(giorni[0].date()), str(giorni[-1].date()), insieme))
f = pd.DataFrame(fuori, columns=["aggiunta", "vecchia", "giorni_uguali", "giorni_comuni", "primo", "ultimo", "mesi_insieme_nell_universo"])
f.to_csv(co.QUI / "risultati" / f"doppioni_storia_{periodo}.csv", index=False)
print(len(f)); print(f.to_string(index=False, max_rows=40))
