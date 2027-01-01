"""Secondo passaggio: tabelle nuove contro le vecchie, contro gli scambi rifatti da me, mesi senza campione, tassi. python3 -m forex.revisioni.repro.secondo_tabelle CARTELLA_CON_LE_VECCHIE"""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd
from forex.ricerca import spese, coppie, dati, scarica
V = Path(sys.argv[1]); T = Path("forex/ricerca/dati/revisione"); M = {2016: 2, 2017: 5, 2018: 8, 2019: 11, 2020: 3, 2021: 6, 2022: 9, 2023: 4, 2024: 10}
o = pd.read_csv(V / "diff_old.csv"); o["mese"] = o.anno.map(M); n = pd.read_csv("forex/ricerca/differenze.csv"); j = o.merge(n, on=["coppia", "anno", "mese", "giorno", "ora"], how="outer", suffixes=("_o", "_n"), indicator=True)
print("celle vecchie ritrovate uguali", int(((j._merge == "both") & ((j.media_o / j.media_n - 1).abs() < 1e-3)).sum()), "diverse", int(((j._merge == "both") & ((j.media_o / j.media_n - 1).abs() >= 1e-3)).sum()), "perse", int((j._merge == "left_only").sum()), "nuove", int((j._merge == "right_only").sum()))
g = n.groupby("coppia").apply(lambda x: x.groupby(["anno", "mese"]).ngroups, include_groups=False); print("mesi per coppia", g.value_counts().to_dict(), "doppie", int(n.duplicated(["coppia", "anno", "mese", "giorno", "ora"]).sum()), "zero o sotto", int((n.media <= 0).sum()), "più grande", n.loc[n.media.idxmax()].to_dict())
e = []
for c, am in (("USDTRY", "202112"), ("USDTRY", "202307"), ("EURTRY", "202112"), ("GBPUSD", "202008"), ("USDTRY", "201804")):
    t = pd.read_parquet(T / f"tick_{c}_{am}.parquet"); t = t[t.utc.notna()]; s = ((t.ask - t.bid) / (t.ask + t.bid) * 2).groupby(t.utc.dt.floor("min").to_numpy()).median(); ny = pd.DatetimeIndex(s.index).tz_localize("UTC").tz_convert("America/New_York"); q = s.groupby([ny.dayofweek, ny.hour]).agg(["mean", "size"]); q = q[q["size"] >= 30]["mean"]; q.index.names = ["giorno", "ora"]
    z = n[(n.coppia == c) & (n.anno == int(am[:4])) & (n.mese == int(am[4:]))].set_index(["giorno", "ora"]).media; e.append((c, am, len(z), len(q), float((z / q - 1).abs().max())))
print("rifatte dagli scambi: coppia, mese, celle, celle mie, scarto massimo", e)
# ogni minuto del 2016-2024 ha un valore, per tutte le coppie
h = pd.date_range("2016-01-01", "2024-12-31 23:59", freq="30min"); nn = []
t0 = time.time()
for c in coppie.TUTTE: v = spese.differenza(c, h); nn.append((c, float(v.min()) * 1e4, float(v.max()) * 1e4, int(np.isnan(v).sum())))
q = pd.DataFrame(nn, columns=["c", "min", "max", "nan"]); print("valori vuoti", q.nan.sum(), "minimo", q["min"].min().round(2), "massimi più alti", q.nlargest(4, "max")[["c", "max"]].values.tolist())
m = dati.minuti("EURUSD"); t0 = time.time(); spese.differenza("EURUSD", m.index); print("secondi per 3,3 milioni di minuti", round(time.time() - t0, 1))
for d in ("2015-12-31 15:00", "2016-01-04 15:00"): print("   prima del 2016", d, spese.differenza("EURUSD", [d]))
print("fine anno:", spese.differenza("EURUSD", ["2024-12-31 23:59"]), "1 gennaio 2025 in ora di Greenwich ma ancora 31 dicembre a New York:", spese.differenza("EURUSD", ["2025-01-01 03:00"]))
# mese per mese: valori usati nel 2020 e per la lira
for c in ("EURNOK", "USDTRY"): print(c, {f"{a}-{k:02d}": round(float(spese.differenza(c, [pd.Timestamp(f"{a}-{k:02d}-15 15:00")])[0]) * 1e4, 1) for a in ((2020,) if c == "EURNOK" else (2018, 2021)) for k in range(1, 13)})
to, tn = (pd.read_csv(f, index_col=0, parse_dates=True) for f in (V / "tassi_old.csv", "forex/ricerca/tassi.csv")); k = pd.date_range("2015-12-28", "2024-12-31"); A, B = (x.reindex(x.index.union(k)).ffill().reindex(k) for x in (to, tn)); D = (A - B).abs() > 1e-9
print("tassi: giorni diversi", D.sum()[D.sum() > 0].to_dict(), [(str(D.index[D[v]][0].date()), str(D.index[D[v]][-1].date()), B.loc[D.index[D[v]][0], v]) for v in D.columns[D.any()]], "ultima riga", tn.index[-1].date(), "noto fino al", spese.tassi().index[-1].date(), "vuoti", int(tn.isna().sum().sum()))
