"""Domanda 1: le date della prova contro un calendario scritto dalle leggi sulle feste.  python3 -m forex.revisioni.repro.p001_calendario"""
import pandas as pd
from forex.revisioni.repro.p001_base import *
f = pd.read_csv(R / "dati/p001/syukujitsu.csv", encoding="cp932"); d = pd.to_datetime(f.iloc[:, 0], format="%Y/%m/%d"); gov = {x for x in d if 2016 <= x.year <= 2025}
mie = set().union(*(feste(a) for a in range(2016, 2026)))
print("feste 2016-2025: governo", len(gov), "mie", len(mie), "solo governo", sorted(str(x.date()) for x in gov - mie), "solo mie", sorted(str(x.date()) for x in mie - gov))
s = scadenze(); print("scadenze mie", len(s), pd.Series([g.year for g in s]).value_counts().sort_index().to_dict())
for v in "ABC":
    o = pd.read_csv(R / f"prova_001/operazioni_{v}.csv", parse_dates=["giorno", "entrata_utc", "uscita_utc"]); u = set(o.giorno)
    print(v, "operazioni", len(o), "giorni", len(u), "fuori dal mio calendario", sorted(u - set(s)), "mie senza operazione", len(set(s) - u), pd.Series([g.year for g in set(s) - u]).value_counts().to_dict())
o = pd.read_csv(R / "prova_001/operazioni_B.csv", parse_dates=["giorno", "entrata_utc", "uscita_utc"]); k = o.giorno.map(lambda g: s[g])
e = (o.entrata_utc - [utc(g, "08:00" if l > 0 else "09:55") for g, l in zip(o.giorno, o.lato)]).dt.total_seconds() / 60; x = (o.uscita_utc - [utc(g, "09:55" if l > 0 else "11:00") for g, l in zip(o.giorno, o.lato)]).dt.total_seconds() / 60
print("ritardo in minuti dell'entrata", e.value_counts().to_dict(), "| dell'uscita", x.value_counts().to_dict())
print("tipo di scadenza (giorni con operazione):", pd.Series([",".join(q) for q in k[o.lato > 0]]).value_counts().to_dict())
print("giorni anticipati per festa o fine settimana:", sum(1 for g, q in s.items() if str(g.day) not in q and q != ["fine"]), "| mesi di 31 giorni con il 30 lavorativo non usato:", sum(1 for m in pd.date_range("2016-01-01", "2024-12-01", freq="MS") if m.days_in_month == 31 and banca_aperta(m + 29 * G1) and m + 29 * G1 not in s))
print("25 dicembre fra le operazioni:", sorted({str(g.date()) for g in o.giorno if (g.month, g.day) == (12, 25)}), "| notizia per 3:", int(o.notizia.sum()), "operazioni su", len(o), "; giorni di fine mese di calendario", len({g for g in o.giorno if g.is_month_end}))
