"""Prova 325: controlli di errore (nessuna versione nuova). Da dove viene il risultato di V1 e se ci sono prezzi impossibili; rifà i rendimenti mensili per un'altra strada."""
import json, warnings
import numpy as np, pandas as pd
from stock.ricerca.prova_325 import conto as K

warnings.filterwarnings("ignore")
f, CA, CR = K.carica(); CA = CA.ffill()
primi = sorted(f.data.unique()); P = CA.reindex(primi); ris = (P.shift(-1) / P - 1)
tutte = pd.read_parquet(K.ESCE / "candidati.parquet").dropna(subset=["indice"])
righe, casi = [], []
for a, x in f.groupby("data"):
    if a == primi[-1]: continue
    r = ris.loc[a]; b, h = x.head(25), x.tail(25); u = tutte[tutte.data == a]
    rb, rh = r.reindex(b.col).fillna(0), r.reindex(h.col).fillna(0)
    righe.append((a, rb.mean(), rh.mean(), r.reindex(u.col).fillna(0).mean()))
    for z, v in ((b, rb), (h, rh)):
        casi += [(str(a.date()), s, float(val), "lungo" if z is b else "corto", i) for s, val, i in zip(z.simbolo, v.to_numpy(), z.indice)]
m = pd.DataFrame(righe, columns=["data", "bassi", "alti", "universo"]).set_index("data"); m.to_csv(K.QUI / "mensili_grezzi.csv")
print("media mensile per 12 (senza spese):", (m.mean() * 12).round(4).to_dict())
print("per anno bassi-alti:", (m.bassi - m.alti).groupby(m.index.year).sum().round(3).to_dict())
c = pd.DataFrame(casi, columns=["data", "simbolo", "resa", "lato", "indice"]); c.sort_values("resa").to_csv(K.ESCE / "casi.csv", index=False)
print("mesi-titolo", len(c), "resa oltre +100%:", int((c.resa > 1).sum()), "sotto -60%:", int((c.resa < -0.6).sum()))
print(c.nlargest(8, "resa").to_string(index=False)); print(c.nsmallest(4, "resa").to_string(index=False))
ch = c[c.lato == "corto"]; senza = ch.resa.clip(upper=0.5).groupby(ch.data).mean().mean() * 12
lu = c[c.lato == "lungo"]; print("con le rese per titolo limitate a +50%: bassi", round(lu.resa.clip(upper=0.5).groupby(lu.data).mean().mean() * 12, 4), "alti", round(senza, 4))
print("indice mediano bassi e alti:", round(lu.indice.median(), 3), round(ch.indice.median(), 3))
