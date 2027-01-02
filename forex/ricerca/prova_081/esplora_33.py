"""Prova 081, trentatreesimo giro: la borsa americana e il dollaro nei giorni normali: dopo un giorno o più giorni di borsa, per posto nel mese e per grandezza; soglie di movimento dal fine mese."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc, segnali as sg
from forex.ricerca.prova_081.lab import riga, tabella, G10
p = rc.prezzi("L"); CAL = rc.CAL; m, n = (x.to_numpy() for x in rc.posti()); attivi = (m <= 2) | (n <= 5); spx = sg.materie("SPXUSD").reindex(CAL).ffill(); r = spx.diff(); s = r.ewm(halflife=40, min_periods=40).std(); R = []
def w(x, g): return pd.DataFrame({v: x / len(g) for v in g}, index=CAL).fillna(0.0)
RIS, SIC = ["AUD", "NZD", "CAD", "NOK", "SEK"], ["JPY", "CHF"]
for k in (1, 2, 3, 5, 10):
    z = (spx.diff(k) / s / np.sqrt(k)).clip(-2, 2)
    for so in (0.0, 1.0):
        x = z.where(z.abs() >= so, 0.0) / 2
        for nome, f in (("tutte contro dollaro", lambda q: w(q, G10)), ("europa", lambda q: w(q, rc.EUROPA)), ("rischio contro rifugio", lambda q: pd.concat([w(q, RIS), -w(q, SIC)], axis=1))):
            for dove, ms in (("sempre", slice(None)), ("giorni normali", ~attivi)):
                q = x.copy(); q[:] = np.where(ms, x, 0.0) if not isinstance(ms, slice) else x; R.append(riga(f"borsa {k}g soglia {so} {nome} {dove}", f(q), "L"))
d = pd.DataFrame(R); d["anni+"] = (d[[str(y) for y in range(2016, 2021)]] > 0).sum(axis=1); print(len(d)); print(d.reindex(d.lordo.abs().sort_values(ascending=False).index).head(14).round(2).set_index("nome").to_string()); print(d.sort_values("netto", ascending=False).head(6).round(2).set_index("nome").to_string())
