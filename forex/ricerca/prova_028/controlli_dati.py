"""Quante entrate mancano e quante uscite arrivano in ritardo, per anno e coppia. Nessun rendimento."""
import pandas as pd
from forex.ricerca.prova_028 import motore as M

ev = M.coppie_di_giorni(M.decisioni())
righe = []
for c in M.COL_DOLLARO:
    i = M.minuti(c).index
    for de, du in ev:
        te, tx = M.ora_ny(de, 16, 0), M.ora_ny(du, 16, 0)
        a, b = i.searchsorted(te), i.searchsorted(tx)
        manca = a >= len(i) or i[a] > te + pd.Timedelta(minutes=5)
        righe.append(dict(coppia=c, data=du.date(), anno=du.year, manca=bool(manca), ritardo=0 if manca else (i[b] - tx).total_seconds() / 60,
                          vecchio=0 if i.searchsorted(M.ora_ny(de, 17, 0)) == 0 else (M.ora_ny(de, 17, 0) - i[i.searchsorted(M.ora_ny(de, 17, 0)) - 1]).total_seconds() / 60))
d = pd.DataFrame(righe)
d.to_csv(M.PASSAGGIO / "controllo_eventi.csv", index=False)
g = d[d.coppia.isin(M.GRUPPO)]
print("gruppo: entrate mancanti per anno", g.groupby("anno").manca.sum().to_dict())
r = g[(~g.manca) & (g.ritardo > 5)]
print("gruppo: uscite oltre 5 minuti", len(r), "per anno", r.anno.value_counts().to_dict(), "minuti mediana/max", r.ritardo.median(), r.ritardo.max())
print("sole: entrate mancanti", d[d.manca].coppia.value_counts().to_dict())
print("per anno USDHUF", d[d.coppia == "USDHUF"].groupby("anno").manca.sum().to_dict())
