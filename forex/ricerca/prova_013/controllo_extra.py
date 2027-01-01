"""Controlli in più: uscite nel minuto d'entrata, la notte pagata, una protezione dai file grezzi."""
import numpy as np, pandas as pd
from pathlib import Path
from forex.ricerca.coppie import G10
from forex.ricerca.prova_013.motore import giorno_scambio
o = pd.read_csv("forex/ricerca/prova_013/operazioni_A.csv.gz", parse_dates=["giorno", "entrata", "uscita"])
for g, h in o.groupby("gruppo"):
    s = h[h.entrata == h.uscita]
    print(g, "uscite nel minuto d'entrata", len(s), "di protezioni", int(h.protezione.sum()), "coppie:", s.coppia.value_counts().head(5).to_dict())
    print(" senza di queste, medio prima e dopo %", round(h[h.entrata != h.uscita].lordo.mean()*100, 5), round(h[h.entrata != h.uscita].netto.mean()*100, 5))
n = o[giorno_scambio(o.entrata) != giorno_scambio(o.uscita)]
print(n[["coppia", "lato", "giorno", "entrata", "uscita", "interessi", "netto"]].to_string(index=False))
t = pd.read_csv("forex/ricerca/tassi.csv", index_col=0, parse_dates=True)
for _, r in n.iterrows():
    v = t.loc[:r.giorno - pd.Timedelta(days=1)].ffill().iloc[-1]
    print("tassi il giorno prima:", r.coppia[:3], v[r.coppia[:3]], r.coppia[3:], v[r.coppia[3:]], "a mano (margine 0,75%):", (r.lato*(v[r.coppia[:3]]-v[r.coppia[3:]])/100-0.0075)/360*(3 if r.giorno.dayofweek == 2 else 1))
st = o[o.protezione & ~o.saltata & (o.coppia == "EURUSD")].iloc[0]
raw = pd.read_parquet(sorted(Path("forex/ricerca/dati/minuti").glob(f"EURUSD_{st.giorno.year}*.parquet"))[0]).loc[st.entrata:st.uscita]
print("protezione EURUSD", st.giorno.date(), st.lato, "entrata", st.entrata, "uscita", st.uscita, "netto", round(st.netto*100, 5), "bid apertura entrata", raw.o.iloc[0], "uscita o/h/l", raw.o.iloc[-1], raw.h.iloc[-1], raw.l.iloc[-1], "estremo prima", raw.l.iloc[:-1].min(), raw.h.iloc[:-1].max())
g = st.giorno; u = lambda h: pd.Timestamp(g.year, g.month, g.day, h).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
full = pd.read_parquet(sorted(Path("forex/ricerca/dati/minuti").glob(f"EURUSD_{g.year}*.parquet"))[0])
w = full[(full.index >= u(15)) & (full.index < u(16))]; print("corpo", round(abs(w.c.iloc[-1] - w.o.iloc[0]), 6))
tb = pd.read_csv("forex/ricerca/differenze.csv")
for tm in (st.entrata, st.uscita):
    ny = tm.tz_localize("UTC").tz_convert("America/New_York"); q = tb[(tb.coppia == "EURUSD") & (tb.giorno == ny.dayofweek) & (tb.ora == ny.hour)].set_index("anno").media
    print("diff a", tm, round((max(q.get(ny.year, q.median()), q.median()) + 1e-4)*100, 5), "%")
