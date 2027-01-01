"""Controllo a mano di un'operazione con una notte: ricalcolata senza il motore. Stampa solo a schermo."""
import pandas as pd
from forex.ricerca import dati, spese

o = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/prova_024/operazioni_C.csv.gz", parse_dates=["giorno", "entrata_utc", "uscita_utc"])
n = o[o.pagati + o.incassati > 0]
ny = lambda s: pd.DatetimeIndex(s).tz_localize("UTC").tz_convert("America/New_York")
print("operazioni con notte", len(n), "per anno", n.giorno.dt.year.value_counts().sort_index().to_dict())
print("per giorno della settimana dell'entrata (0 lunedi)", n.giorno.dt.dayofweek.value_counts().sort_index().to_dict())
r = n[n.coppia == "EURUSD"].iloc[0]
d = dati.minuti("EURUSD", [r.giorno.year])
e, u = d.loc[r.entrata_utc], d.loc[r.uscita_utc]
diff = spese.differenza("EURUSD", [r.entrata_utc])[0]; s = spese.scarto("EURUSD")
netto = u.o * (1 - s) / (e.o * (1 + diff) * (1 + s)) - 1
t = spese.tassi().loc[r.giorno]
notte = (t["EUR"] - t["USD"] - 0.0075) / 360 * (3 if r.giorno.dayofweek == 2 else 1)
print("EURUSD comprata", r.giorno.date(), "entrata NY", ny([r.entrata_utc])[0].strftime("%a %H:%M"), "uscita NY", ny([r.uscita_utc])[0].strftime("%a %H:%M"),
      "| interessi", f"{notte*100:.5f}%", "| coincide", abs(netto + notte - r.netto) < 2e-7)
print("ultimo minuto presente prima delle 17:00:", ny(d.index[(d.index > r.entrata_utc) & (d.index < r.uscita_utc)][-1:]).strftime("%a %H:%M").tolist())
