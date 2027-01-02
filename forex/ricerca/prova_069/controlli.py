"""Prova 69: controlli sui dati, prima di ogni rendimento."""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_069 import comune

g = pd.bdate_range("2016-01-01", "2024-12-31")
pesi = comune.pesi("A", g)
presenti, saltate_e, saltate_x = {}, {}, {}
me, mx, tot = (pd.Series(0, index=g) for _ in range(3))
for v in comune.NOVE:
    r = pd.read_parquet(comune.OUT / f"{comune.coppia_di(v)}.parquet").set_index("giorno")
    dentro = pesi[v] != 0
    fine = pd.Series(comune.istante17(g), index=g)
    senza_e = r["pe"].isna()
    senza_x = ~senza_e & (r["px"].isna() | (r["tx"] >= fine))
    tot += dentro.astype(int); me += (dentro & senza_e).astype(int); mx += (dentro & senza_x).astype(int)
t = pd.DataFrame({"coppie_giorno": tot, "senza_entrata": me, "senza_uscita": mx}).groupby(g.year).sum()
t["quota_saltate"] = (t["senza_entrata"] + t["senza_uscita"]) / t["coppie_giorno"] * 100
t["soglia"] = np.where(t.index == 2023, 35.0, 8.0)
t.to_csv(comune.OUT / "controllo1.csv")
print(t.round(2).to_string())
print("controllo 1:", "passa" if (t["quota_saltate"] <= t["soglia"]).all() else "NON PASSA")

r = pd.read_parquet(comune.OUT / "EURUSD.parquet")
for c in ["EURUSD", "AUDUSD", "NZDUSD", "USDCAD"]:
    r = pd.read_parquet(comune.OUT / f"{c}.parquet")
    e = comune.istanti_8 if False else (pd.DatetimeIndex(r["giorno"][r["pe"].notna()]) + pd.Timedelta(hours=8)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    s = (spese.differenza(c, e) + 2 * spese.scarto(c)).mean() * 1e4
    f = comune.forti(e)
    con = (spese.differenza(c, e, f) + 2 * spese.scarto(c) * np.where(f, 3, 1)).mean() * 1e4
    print(f"controllo 2 {c}: {s:.2f} punti base (con le ore per 3: {con:.2f}; entrate in ora per 3: {f.mean()*100:.1f} su 100)")
