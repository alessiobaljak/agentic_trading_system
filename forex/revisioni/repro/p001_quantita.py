"""Domanda 8: quanto c'è in vendita e in acquisto al primo livello di Dukascopy quando partono gli ordini; HistData e Dukascopy sono la stessa fonte dal 2019?
python3 -m forex.revisioni.repro.p001_quantita CARTELLA_HISTDATA CARTELLA_DUKASCOPY"""
import sys
import forex.revisioni.repro.p001_scambi as Z
from forex.revisioni.repro.p001_base import *
S = scadenze(); d = pd.concat([pd.read_parquet(f) for f in sorted(Path(sys.argv[2]).glob("20*.parquet"))]).sort_values("timestamp"); t = d.timestamp.to_numpy("int64")
for o, col in (("08:00", "askVolume"), ("09:55", "bidVolume"), ("11:00", "askVolume")):
    v = []; tot = []
    for g in S:
        z = int(utc(g, o).value // 10**6); k = np.searchsorted(t, z, side="right") - 1
        if k >= 0 and z - t[k] < 120_000 and k + 1 < len(t): v.append((g.year, d[col].iloc[k])); w = d[col].iloc[k:np.searchsorted(t, z + 1000)]; tot.append(w.min())
    v = pd.DataFrame(v, columns=["a", "v"]); print(o, col, "casi", len(v), "| quantità al primo livello: 5° percentile %.2f mediana %.2f | minimo nel primo secondo: 5° %.2f mediana %.2f | sotto 0,1: %d, sotto 0,05: %d" % (v.v.quantile(.05), v.v.median(), np.quantile(tot, .05), np.median(tot), (v.v < .1).sum(), (v.v < .05).sum()), "| mediana per anno", v.groupby("a").v.median().round(2).to_dict())
print("unità:", "min", round(float(np.min(d.askVolume)), 4), "mediana", round(float(np.median(d.askVolume)), 2), "max", round(float(np.max(d.askVolume)), 1))
r = []
for g in S:
    for o in ("08:00", "09:55", "11:00"):
        a, b = Z.finestra("hist", utc(g, o)), Z.finestra("duka", utc(g, o))
        if a is None or b is None: continue
        x = set(zip(np.round(a[0], 3), np.round(a[1], 3), np.round(a[2], 3))); y = set(zip(np.round(b[0], 3), np.round(b[1], 3), np.round(b[2], 3))); r.append((g.year, len(x & y) / max(1, len(x))))
print("scambi HistData identici a Dukascopy (istante e due prezzi), quota media per anno:", pd.DataFrame(r, columns=["a", "q"]).groupby("a").q.mean().round(2).to_dict())
for a in (2016, 2017, 2018, 2019, 2020, 2024):
    g = T(a, 12, 25); print("25 dicembre", a, {o: [None if (w := Z.finestra(f, utc(g, o))) is None else len(w[0]) for f in ("hist", "duka")] for o in ("08:00", "09:55", "11:00")})
h = Z.raccogli("hist", list(S)); k = Z.raccogli("duka", list(S)); f = fxcm()
for n, z in (("HistData", h), ("Dukascopy", k)):
    u = Z.conto(z, "0.0"); print(n, "2018 senza il 25 dicembre, scarto 0,2: %.2f%%" % (100 * ((1 + u.conto[(u.index.year == 2018) & ~((u.index.month == 12) & (u.index.day == 25))]).prod() - 1)))
# gli altri giorni lavorativi: la discesa dopo le 9:55 in pochi secondi c'è anche lì?
a = Z.raccogli("hist", Z.ALTRI); print("negli altri giorni, costo del ritardo di chi vende alle 9:55, pb:", {q: round(float((1 - a[f"b09:55_{q}"] / a["b09:55_0.0"]).mean() * 1e4), 2) for q in (1., 2., 5., 10., 60.)})
e = h.copy(); print("per anno, costo di 5 secondi di ritardo alle 9:55:", (1 - e["b09:55_5.0"] / e["b09:55_0.0"]).groupby(e.index.year).mean().mul(1e4).round(2).to_dict(), "| di 1 secondo:", (1 - e["b09:55_1.0"] / e["b09:55_0.0"]).groupby(e.index.year).mean().mul(1e4).round(2).to_dict())
