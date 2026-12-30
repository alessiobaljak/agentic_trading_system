"""Passo 5: controlli sui dati (VIX, contratti, aste di VIXY). Uso: python3 05_dati.py <cartella yahoo>"""
import sys; sys.dont_write_bytecode = True
import motore as m, pandas as pd, numpy as np
Y = sys.argv[1]; pd.set_option("display.width", 200)
vix = pd.read_csv(m.D / "VIX.csv", parse_dates=["DATE"]).set_index("DATE").CLOSE; yv = m.yahoo(Y, "VIX").close
j = pd.concat([vix, yv], axis=1, keys=["c", "y"]).dropna(); d = (j.c - j.y).abs(); print("VIX Cboe contro Yahoo: giorni", len(j), "diff > 0,02:", (d > .02).sum(), "max", d.max(), "| dal 2015:", (d["2015":] > .02).sum(), d["2015":].max())
print("ordine e doppi", vix.index.is_monotonic_increasing, vix.index.duplicated().sum(), "ultimo", vix.index[-1].date())
s = pd.read_csv(m.SEG, parse_dates=["g", "scadenza"]).set_index("g"); print("VIX nel segnale uguale a Yahoo (diff max)", (s.VIX - yv.reindex(s.index)).abs().max())
vx = pd.read_csv(m.D / "VX.csv.gz", parse_dates=["Trade Date", "scadenza"]); print("contratti", vx.scadenza.nunique(), "ultimo giorno", vx["Trade Date"].max().date(), "doppi", vx.duplicated(["Trade Date", "scadenza"]).sum())
q = vx.merge(s.reset_index()[["g", "scadenza"]], left_on=["Trade Date", "scadenza"], right_on=["g", "scadenza"])
print("contratto usato: giorni", len(q), "volume 0", (q["Total Volume"] == 0).sum(), "volume minimo", q["Total Volume"].min(), "regolamento fuori da minimo-massimo oltre 0,1:", ((q.Settle > q.High + .1) | (q.Settle < q.Low - .1)).sum())
r = s.F.pct_change().abs(); print("salti F oltre 25%", r[r > .25].round(2).to_dict().__len__(), "| F/VIX min max", (s.F / s.VIX).min().round(2), (s.F / s.VIX).max().round(2)); print("h: min, max", s.h.min(), s.h.max())
g, A, C, K, dv = m.prezzi(Y); a, b = m.grezzi(); a = a[a.sim == "VIXY"].set_index("g").reindex(g); b = b[b.sim == "VIXY"].set_index("g").reindex(g); y = m.yahoo(Y, "VIXY").reindex(g)
su = m.stato(g); cambia = np.r_[True, su[1:] != su[:-1]]; mese = np.r_[True, g.month[1:] != g.month[:-1]]; ord_ = (cambia & (su | np.r_[False, su[:-1]])) | (mese & su)
f = K.VIXY[::-1].cumprod()[::-1].shift(-1).fillna(1.0)          # prodotto dei frazionamenti dopo g
yo, yc = y.open * f, y.close * f; r0 = (b.c / yc).median(); yo, yc = yo * r0, yc * r0
for nome, z, w in (("apertura asta / barra", a.ap, b.o), ("apertura asta / Yahoo", a.ap, yo), ("chiusura asta / barra", a.ch, b.c), ("chiusura asta / Yahoo", a.ch, yc)):
    e = (z / w - 1).dropna(); print(f"{nome}: giorni {len(e)} mediana {1e4*e.median():.1f} pb, |diff| media {1e4*e.abs().mean():.1f} pb, 99% {1e4*e.abs().quantile(.99):.0f}, max {1e4*e.abs().max():.0f} pb ({e.abs().idxmax().date()}); nei giorni d'ordine media {1e4*e.reindex(g[ord_]).mean():.1f}, |media| {1e4*e.reindex(g[ord_]).abs().mean():.1f}, max {1e4*e.reindex(g[ord_]).abs().max():.0f}")
print("giorni d'ordine su VIXY", ord_.sum(), "aste d'apertura mancanti", a.ap.isna().sum(), "nei giorni d'ordine", a.ap[ord_].isna().sum(), "| chiusura mancante", a.ch.isna().sum())
print("azioni nell'asta d'apertura, giorni d'ordine", a.ap_n[ord_].describe(percentiles=[.05, .1, .25, .5]).round(0).to_dict()); print("borsa", a.ap_x[ord_].value_counts().to_dict())
print("valore in $ mediano dell'asta", (a.ap_n * a.ap)[ord_].median().round(0), "sotto 5.000 $:", ((a.ap_n * a.ap)[ord_] < 5000).sum(), "| volume del giorno mediano", b.v[ord_].median())
