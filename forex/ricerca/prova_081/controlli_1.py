"""Prova 081: controlli sulle ricette. Spesa doppia, ritardi, ore, senza i mesi migliori, per gamba, per valuta, giorni da guardare."""
import sys
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.conto import conto, operazioni, riassunto
n = int(sys.argv[1]); R = []
def riga(nome, **k): s, d, G = rc.ricetta(n, **k); r = riassunto(s); R.append({"nome": nome, **{x: r[x] * 100 if x not in ("sharpe", "t", "mesi") else r[x] for x in r}}); return s, d, G
s, d, G = riga("base"); riga("differenza doppia", doppia=True); riga("taglia libera", minimo=0.0)
for r in (1, 2): riga(f"ritardo {r} giorni", ritardo=r)
for o in (3, 7, 9, 11, 12, 13, 15): riga(f"ora {o} New York", ora=o)
print(pd.DataFrame(R).set_index("nome").round(2).to_string()); o = operazioni(d, G, rc.ORA); print("operazioni", len(o), "vinte %", round((o.netto_conto > 0).mean() * 100, 1), "lordo bp", round(np.average(o.lordo_bp, weights=o.quota_media), 1), "netto bp", round(np.average(o.netto_bp, weights=o.quota_media), 1), "media semplice lordo/netto", round(o.lordo_bp.mean(), 1), round(o.netto_bp.mean(), 1))
m = (1 + s).groupby(s.index.to_period("M")).prod() - 1; t = m.sort_values(ascending=False); print("mesi: migliori", t.head(4).round(3).to_dict(), "peggiori", t.tail(4).round(3).to_dict()); print("Sharpe mensile", round(m.mean() / m.std() * 12 ** .5, 2), "senza i 6 migliori", round(t[6:].mean() / t[6:].std() * 12 ** .5, 2), "peggior giorno", s.idxmin().date(), round(s.min() * 100, 2))
tot = sum(G[x] for x in ("prezzo", "differenza", "scarto", "notte")); pc = tot.sum().loc[lambda x: x != 0].sort_values(); print("per coppia (punti di conto)", (pc * 100).round(1).to_dict())
val = {}
for c in tot:
    for v, k in ((c[:3], 1), (c[3:], 1)): val[v] = val.get(v, 0) + tot[c].sum() / 2
print("per valuta, quota %", {k: round(x / tot.sum().sum() * 100) for k, x in sorted(val.items(), key=lambda q: -q[1]) if x}); print("giorni:", {g: round(s.get(pd.Timestamp(g), np.nan) * 100, 2) for g in ("2016-06-24", "2016-10-07", "2016-11-09", "2019-01-03", "2020-03-19")}); print("spese l'anno (punti):", {x: round(d[x].sum() * 20, 2) for x in ("prezzo", "differenza", "scarto", "notte_incassata", "notte_pagata")})
