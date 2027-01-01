"""Punto 2: il mese a campione vale per tutto l'anno? differenza vera di altri mesi contro la tabella, ore 3-16 e 17-2 di New York. python3 -m forex.revisioni.repro.strumenti_mesi"""
import numpy as np, pandas as pd
from pathlib import Path
from forex.ricerca import spese
T = Path("forex/ricerca/dati/revisione"); pd.set_option("display.width", 220); R = []
for f in sorted(T.glob("tick_*.parquet")):
    _, c, am = f.stem.split("_"); t = pd.read_parquet(f); t = t[t.utc.notna()]; s = (t.ask - t.bid) / (t.ask + t.bid) * 2e4; m = s.groupby(t.utc.dt.floor("min").to_numpy()).median(); i = pd.DatetimeIndex(m.index)
    h = i.tz_localize("UTC").tz_convert("America/New_York").hour; q = (spese.differenza(c, i) - spese.RICARICO) * 1e4; g = (h >= 3) & (h < 16)
    R.append(dict(coppia=c, mese=am, vera_giorno=m[g].mean(), tab_giorno=q[g].mean(), vera_notte=m[~g].mean(), tab_notte=q[~g].mean(), rapporto_giorno=q[g].mean() / m[g].mean(), rapporto_notte=q[~g].mean() / m[~g].mean(), giro_vero=m[g].mean() + 1 + 2e4 * spese.scarto(c), giro_tab=q[g].mean() + 1 + 2e4 * spese.scarto(c)))
r = pd.DataFrame(R); r["tipo"] = np.where(r.coppia.str.contains("TRY"), "lira", np.where(r.mese.str[:4] == "2020", "2020", "altri")); print(r.sort_values(["tipo", "mese"]).round(2).to_string(index=False)); print(r.groupby("tipo")[["rapporto_giorno", "rapporto_notte"]].median().round(2).to_string())
