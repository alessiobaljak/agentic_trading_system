"""Revisione 028/029: versioni B e C rifatte con il mio programma, contro i file delle prove."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from forex.ricerca import spese
from forex.revisioni.repro.p028_conti import R, T, COPPIE, mio, grezzi, esegui, TS
def b(m):
    su = [TS.loc[r.de - pd.Timedelta(days=1), r.coppia[:3] if r.lato == 1 else r.coppia[3:]] > TS.loc[r.de - pd.Timedelta(days=1), "USD"] for r in m.itertuples()]
    m = m[np.array(su)].copy(); return m, None
# nella prova 028 il numero di valute ammesse conta tutte le nove (quota non redistribuita se manca il prezzo); nella 029 solo quelle con il prezzo
def n_ammesse(de): return sum(TS.loc[de - pd.Timedelta(days=1), (c[:3] if c.endswith("USD") else c[3:])] > TS.loc[de - pd.Timedelta(days=1), "USD"] for c in COPPIE)
for nome, a, f in (("028 B", 2016, "prova_028/operazioni_B.csv.gz"), ("029 B", 2000, "prova_029/operazioni_B.csv.gz")):
    m, _ = b(pd.read_parquet(T / f"netti_{a}.parquet")); tutte = {d: n_ammesse(d) for d in m.de.unique()}; presenti = m.groupby("data").coppia.transform("size")
    for lab, n in (("conta tutte", m.de.map(tutte)), ("conta le presenti", presenti)):
        g = (m.netto * (3 / n).clip(upper=1)).groupby(m.data).sum(); an = (1 + g).groupby(g.index.year).prod() - 1; s = pd.read_csv(R / f); print(nome, lab, "operazioni", len(m), "loro", len(s), f"somma {g.sum()*100:.2f} loro {(s.netto*s.peso).sum()*100:.2f}", "anni in perdita", [int(y) for y in an.index if an[y] <= 0], "eventi", len(g))
q = pd.concat([esegui(c, grezzi(c), mio[mio.year >= 2016], (16, 0), (13, 55)) for c in COPPIE]); v = []
for r in q.itertuples():
    d = float(spese.differenza(r.coppia, [r.t1 if r.lato == 1 else r.t2])[0]); u = r.t2.tz_localize("UTC").tz_convert("America/New_York"); k2 = 3 if abs(u.hour * 60 + u.minute - 840) <= 5 else 1; s = 2e-5
    v.append((r.rap * (1 - s * k2) / ((1 + d) * (1 + s)) - 1 if r.lato == 1 else -(r.rap * (1 + d * k2) * (1 + s * k2) / (1 - s) - 1) * r.conv) + r.notte)
g = (pd.Series(v, index=q.data.to_numpy()) / 3).groupby(level=0).sum(); s = pd.read_csv(R / "prova_028/operazioni_C.csv.gz"); print("028 C operazioni", len(q), "loro", len(s), f"somma {g.sum()*100:.2f} loro {(s.netto*s.peso).sum()*100:.2f}")
# la riunione annullata del 18 marzo 2020
o = pd.read_parquet(T / "altri_giorni.parquet"); z = o[o.data == "2020-03-18"].lordo.sum() / 3; m = pd.read_parquet(T / "netti_2016.parquet"); e = m.groupby("data").netto.sum() / 3; y = (1 + e[e.index.year == 2020]).prod() * (1 + z - .0015) - 1; print(f"18 marzo 2020 (annullata il 15): {z*100:.1f}% lordo; il 2020 sarebbe {y*100:+.1f}%")
