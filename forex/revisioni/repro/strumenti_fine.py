"""Punto 2, ultimi conti: chiusura delle 16:55-16:59, ordini d'acquisto in attesa a cavallo delle 17:00 (guadagno nel modello contro il vero), eccesso del 2020 per gruppo, buchi 2023 negli scambi. python3 -m forex.revisioni.repro.strumenti_fine"""
import numpy as np, pandas as pd
from pathlib import Path
from forex.ricerca import spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
T = Path("forex/ricerca/dati/revisione"); D = Path("forex/ricerca/dati/minuti"); SW = np.lib.stride_tricks.sliding_window_view; C, O = [], []
for f in sorted(T.glob("tick_*.parquet")):
    _, c, am = f.stem.split("_"); gr = "lira" if "TRY" in c else ("2020" if am[:4] == "2020" else ("principali e incroci" if c in PRINCIPALI + INCROCI else "altre"))
    t = pd.read_parquet(f); t = t[t.utc.notna()]; k = t.utc.dt.floor("min").to_numpy(); b = t.bid.groupby(k).agg(["first", "min", "last"]).set_axis(["o", "l", "c"], axis=1); a = t.ask.groupby(k).agg(["min", "last"]).set_axis(["al", "ac"], axis=1); m = b.join(a); s = (t.ask / t.bid - 1).groupby(k).median()
    i = pd.DatetimeIndex(m.index); ny = i.tz_localize("UTC").tz_convert("America/New_York"); mm = np.asarray(ny.hour * 60 + ny.minute); d = spese.differenza(c, i); sel = (mm >= 1015) & (mm < 1020)
    C.append(dict(gr=gr, c=c, am=am, err_1655=(s.to_numpy()[sel].mean() - (d[sel] - 1e-4).mean()) * 1e4))
    # ordine d'acquisto 10 punti base sotto il prezzo d'acquisto, messo ogni 7 minuti, vale 60 minuti, uscita al prezzo di vendita 60 minuti dopo la scadenza
    j = np.arange(0, len(m) - 130, 7); al, lo, bc = m.al.to_numpy() * 1.0001, m.l.to_numpy() * (1 + d), m.c.to_numpy(); lv = m.ac.to_numpy()[j] * 1.0001 * .999
    mod, ver = SW(lo, 60).min(1)[j + 1] <= lv * (1 - spese.scarto(c)), SW(al, 60).min(1)[j + 1] <= lv; g = bc[j + 121] / lv - 1; notte = SW((mm >= 1015) & (mm < 1080), 60).any(1)[j + 1]
    for nome, q in (("a cavallo delle 17:00", notte), ("altre ore", ~notte)): O.append(dict(gr=gr, ore=nome, n=q.sum(), mod=(mod & q).sum(), ver=(ver & q).sum(), g_mod=g[mod & q].sum() * 1e4, g_ver=g[ver & q].sum() * 1e4, falsi=(mod & ~ver & q).sum(), g_falsi=g[mod & ~ver & q].sum() * 1e4))
C = pd.DataFrame(C); print("16:55-16:59: differenza vera meno tabella, punti base"); print(C.groupby("gr").err_1655.agg(["mean", "min", "max", "size"]).round(2).to_string())
o = pd.DataFrame(O).groupby(["gr", "ore"]).sum(); print("ordini d'acquisto in attesa"); print(pd.DataFrame({"ordini": o.n, "eseguiti modello": o["mod"], "veri": o.ver, "falsi su 100 eseguiti": 100 * o.falsi / o["mod"], "guadagno medio modello pb": o.g_mod / o["mod"], "guadagno medio vero pb": o.g_ver / o.ver, "guadagno medio dei falsi pb": o.g_falsi / o.falsi}).round(2).to_string())
d = pd.read_csv("forex/ricerca/differenze.csv"); d = d[(d.ora >= 3) & (d.ora < 16) & (d.giorno < 5)]; p = d.pivot_table(index="coppia", columns="anno", values="media") * 1e4; e = p[2020] - p.median(axis=1); g28 = PRINCIPALI + INCROCI
print("eccesso della tabella 2020 di giorno, punti base a giro: 28 coppie", round(e[g28].mean(), 2), "altre 20", round(e[[c for c in TUTTE if c not in g28]].mean(), 2), "| spesa di un giro tipica 28:", round(p.median(axis=1)[g28].mean() + 1.4, 2), "altre 20:", round(p.median(axis=1)[[c for c in TUTTE if c not in g28]].mean() + 3, 2))
t = pd.read_parquet(T / "tick_ZARJPY_202305.parquet"); m = pd.read_parquet(D / "ZARJPY_2023.parquet").loc["2023-05"]; print("buchi 2023, ZARJPY maggio: minuti nelle candele", len(m), "minuti negli scambi", t.utc.dt.floor("min").nunique())
# la copertura incrociata: quante ore mancanti di EURUSD nel 2023 si ricostruiscono da altre due coppie
H = {}
for c in "EURUSD EURGBP GBPUSD EURJPY USDJPY EURCHF USDCHF EURCAD USDCAD EURAUD AUDUSD".split():
    x = pd.read_parquet(D / f"{c}_2023.parquet").loc["2023-02-20":"2023-07-28"]; H[c] = set(x.index)
tutti = set().union(*H.values()); manca = tutti - H["EURUSD"]; r = (H["EURGBP"] & H["GBPUSD"]) | (H["EURJPY"] & H["USDJPY"]) | (H["EURCHF"] & H["USDCHF"]) | (H["EURCAD"] & H["USDCAD"]) | (H["EURAUD"] & H["AUDUSD"]); print("minuti mancanti di EURUSD (20 feb - 28 lug 2023)", len(manca), "ricostruibili da altre due coppie", len(manca & r), f"{len(manca & r) / len(manca):.0%}")
x = {c: pd.read_parquet(D / f"{c}_2023.parquet").loc["2023-02-20":"2023-07-28", "c"].astype(float) for c in ("EURUSD", "EURGBP", "GBPUSD")}; z = pd.concat(x, axis=1).dropna(); q = (z.EURGBP * z.GBPUSD / z.EURUSD - 1) * 1e4; print("   errore della ricostruzione euro-sterlina per sterlina-dollaro, punti base: mediana", round(q.median(), 2), "95 su 100 entro", round((q - q.median()).abs().quantile(.95), 2))
