"""Punto 2: la differenza dentro l'ora (17:00-17:05 di New York, minuti dei dati, ultimi minuti prima delle 17) contro la tabella. python3 -m forex.revisioni.repro.strumenti_diff_minuti"""
import numpy as np, pandas as pd
from pathlib import Path
from forex.ricerca import spese
T = Path("forex/ricerca/dati/revisione"); pd.set_option("display.width", 250); r = []
for f in sorted(T.glob("tick_*.parquet")):
    _, c, am = f.stem.split("_"); t = pd.read_parquet(f); t = t[t.utc.notna()]; s = (t.ask - t.bid) / (t.ask + t.bid) * 2e4
    k = t.utc.dt.floor("min"); m = s.groupby(k.to_numpy()).median(); i = pd.DatetimeIndex(m.index); ny = i.tz_localize("UTC").tz_convert("America/New_York"); ld = i.tz_localize("UTC").tz_convert("Europe/London")
    mm = ny.hour * 60 + ny.minute; ml = ld.hour * 60 + ld.minute; q = pd.Series((spese.differenza(c, i) - spese.RICARICO) * 1e4, index=m.index); d = {"coppia": c, "mese": am}
    # primo prezzo disponibile dalle 17:00 in poi, giorno per giorno
    for n, sel in (("16:55-16:59", (mm >= 1015) & (mm < 1020)), ("17:00-17:04", (mm >= 1020) & (mm < 1025)), ("17:05-17:14", (mm >= 1025) & (mm < 1035)), ("17:15-17:29", (mm >= 1035) & (mm < 1050)), ("17:30-17:59", (mm >= 1050) & (mm < 1080)),
                   ("18:00-18:04", (mm >= 1080) & (mm < 1085)), ("8:30", mm == 510), ("8:29", mm == 509), ("10:00", mm == 600), ("Londra 16:00", ml == 960), ("Londra 8:00-8:04", (ml >= 480) & (ml < 485))):
        d[n] = f"{m[sel].mean():.1f}/{q[sel].mean():.1f}"
    dom = (ny.dayofweek == 6) & (mm < 1035); d["domenica 17:00-17:14"] = f"{m[dom].mean():.1f}/{q[dom].mean():.1f}"; r.append(d)
print("differenza vera / tabella senza ricarico, in punti base"); print(pd.DataFrame(r).to_string(index=False))
