"""Prova 147: controlli accanto (non sono versioni): eventi scartati dal controllo del salto, deposito all'ultimo minuto."""
import pandas as pd
from stock.ricerca.prova_147.prova import carica, RIS, COSTO
from stock.ricerca.prova_147.eventi import calendario
E, S, B = carica(); cal = calendario()
k = pd.read_csv(RIS / "eventi_prezzi.csv", parse_dates=["efficacia", "ultimo_giorno"])
R = []
for r in k[k.stato.isin(["salto non visto", "salto prima dell'acquisto"])].itertuples():
    b = B[(r.cik, r.efficacia)]; i = cal.searchsorted(r.efficacia); v = b[b.index >= cal[i + 5]]
    R.append(dict(sim=r.sim_prezzo, giorno=str(r.efficacia.date()), n=r.n, netto=(v.open.iloc[0] * (1 - COSTO) if len(v) else 0) - b.close[cal[i - 1]] * (1 + COSTO)))
x = pd.DataFrame(R); x.to_csv(RIS / "scartati_dal_salto.csv", index=False)
g = k[k.stato == "buono"]
print("scartati dal salto", len(x), "somma $", round(x.netto.sum(), 2), "in guadagno", int((x.netto > 0).sum()))
print("buoni", len(g), "con una seduta di anticipo in più", int(g.anticipo_una_seduta_in_piu.sum()))
