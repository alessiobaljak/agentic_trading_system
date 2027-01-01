"""Revisione strumenti comuni, punto 1: ora e ora legale. python3 -m forex.revisioni.repro.strumenti_ora"""
import numpy as np, pandas as pd
from pathlib import Path
D = Path("forex/ricerca/dati/minuti")
def leggi(c):
    return pd.concat([pd.read_parquet(D / f"{c}_{a}.parquet") for a in range(2016, 2025)]).sort_index()
def cambio(anno):
    us = pd.date_range(f"{anno}-03-01", f"{anno}-03-31"); us_in = us[us.dayofweek == 6][1]
    n = pd.date_range(f"{anno}-11-01", f"{anno}-11-30"); us_out = n[n.dayofweek == 6][0]
    eu_in = us[us.dayofweek == 6][-1]; o = pd.date_range(f"{anno}-10-01", f"{anno}-10-31"); eu_out = o[o.dayofweek == 6][-1]
    return us_in, eu_in, eu_out, us_out
if __name__ != "__main__": raise SystemExit
coppie = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD"]
R, ap = [], []
for c in coppie:
    d = leggi(c); ny = d.index.tz_localize("UTC").tz_convert("America/New_York")
    r = np.log(d["c"] / d["c"].shift()).abs() * 1e4; r[d.index.to_series().diff() > pd.Timedelta("2min")] = np.nan
    w = pd.DataFrame({"r": r.to_numpy(), "g": ny.tz_localize(None).normalize(), "m": ny.hour * 60 + ny.minute, "dow": ny.dayofweek}); R.append(w.assign(c=c))
    w["sett"] = w["g"] - pd.to_timedelta((w["dow"] + 1) % 7, unit="D")
    dom = w[w.dow == 6].groupby("sett")["m"].min(); ven = w[w.dow == 4].groupby("sett")["m"].max(); sab = w[w.dow == 5].groupby("sett").size()
    ap.append(pd.DataFrame({"dom": dom, "ven": ven, "sab": sab}).assign(c=c))
R = pd.concat(R); ap = pd.concat(ap).reset_index()
def dentro(g):
    u, e, eo, uo = cambio(g.year); return "marzo" if u <= g < e else ("autunno" if eo <= g < uo else "normale")
ap["fase"] = [dentro(g) for g in ap["sett"]]; ap["anno"] = ap["sett"].dt.year
print("prima candela della domenica e ultima del venerdì, in minuti da mezzanotte di New York (1020 = 17:00): mediana, minimo, massimo")
print(ap.groupby(["anno", "fase"])[["dom", "ven"]].agg(["median", "min", "max"]).to_string())
strane = ap[(ap.dom < 1015) | (ap.dom > 1090) | (ap.ven > 1021) | (ap.ven < 990)]; print("settimane strane\n", strane.groupby("sett").agg({"dom": "median", "ven": "median", "c": "count"}).to_string())
# 8:30 di New York: giorno per giorno, minuto 8:30 contro 7:30 e 9:30 (spostamento di un'ora) fra i giorni con un colpo netto
p = R[R.dow < 5].groupby(["g", "m"])["r"].mean().unstack()
base = p.loc[:, 420:600].median(axis=1); quale = {}
for k, nome in ((450, "7:30"), (510, "8:30"), (570, "9:30")): quale[nome] = p[k] / base
q = pd.DataFrame(quale).dropna(); q["max"] = q.max(axis=1); q["ora"] = q[["7:30", "8:30", "9:30"]].idxmax(axis=1)
q["fase"] = [dentro(g) for g in q.index]; q["anno"] = q.index.year; f = q[q["max"] > 8]
print("giorni con un colpo oltre 8 volte la mediana, a che ora cade\n", f.groupby(["anno", "fase", "ora"]).size().unstack(fill_value=0).to_string())
