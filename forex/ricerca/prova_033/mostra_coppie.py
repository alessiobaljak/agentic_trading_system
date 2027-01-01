"""Prova 033: riassunto della tabella delle coppie sole."""
import pandas as pd
from forex.ricerca.prova_033 import motore as m

t = pd.read_csv(m.QUI / "per_coppia.csv").sort_values("netto_totale", ascending=False)
print("in guadagno", int((t.netto_totale > 0).sum()), "su", len(t), "| lordo medio>0", int((t.lordo_medio > 0).sum()), "| doppia>0", int((t.netto_differenza_doppia > 0).sum()), "| passa", int((t.esito == "esame intero: passa").sum()))
for nome, x in (("prime", t.head(5)), ("ultime", t.tail(5))):
    for _, r in x.iterrows():
        print(nome, r.coppia, f"tot {r.netto_totale*100:.1f}% annuo {r.rendimento_annuo*100:.2f}% t {r.t_robusto:.2f} p {r.probabilita:.2f} anni neg {r.anni_in_perdita} mesi {r.mesi_in_guadagno:.0f} ops {r.operazioni} disc {r.discesa_max*100:.0f}%")
print("minimo anni in perdita", t.anni_in_perdita.min(), "max t", round(t.t_robusto.max(), 2), "max p", round(t.probabilita.max(), 2), "coppie con un solo tipo zero anni neg", t[t.anni_in_perdita == t.anni_in_perdita.min()].coppia.tolist())
o = t.operazioni
print("per operazione (media pesata) %:", {k: round(float((t[k] * o).sum() / o.sum()) * 100, 4) for k in ["lordo_medio", "spese_medie", "notte_pagata_media", "notte_incassata_media", "netto_medio"]}, "ops", int(o.sum()), "saltate", int(t.aperture_saltate.sum()))
