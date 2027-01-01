"""Punto 2: riapertura della domenica e chiusura delle 17:00 di New York: differenza vera contro tabella minuto per minuto, e quanto del salto in prezzo di vendita è solo la differenza che si allarga. python3 -m forex.revisioni.repro.strumenti_domenica"""
import numpy as np, pandas as pd
from pathlib import Path
from forex.ricerca import spese
T = Path("forex/ricerca/dati/revisione"); pd.set_option("display.width", 250); R, S = [], []
for f in sorted(T.glob("tick_*.parquet")):
    _, c, am = f.stem.split("_")
    if "TRY" in c: continue
    t = pd.read_parquet(f); t = t[t.utc.notna()]; t["med"] = (t.bid + t.ask) / 2; ny = t.utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York"); t["m"] = (ny.dt.hour * 60 + ny.dt.minute).to_numpy(); t["w"] = ny.dt.dayofweek.to_numpy(); t["g"] = ny.dt.date.to_numpy()
    prima = t[t.m < 1020].groupby("g")[["bid", "ask", "med"]].last(); prima.index = pd.to_datetime(prima.index)
    for g, x in t[(t.m >= 1020) & (t.m < 1140)].groupby("g"):
        g = pd.Timestamp(g); p = prima[prima.index <= g]
        if p.empty: continue
        p = p.iloc[-1]; dom = x.w.iloc[0] == 6
        for m0, m1 in ((0, 1), (1, 5), (5, 15), (15, 30), (30, 60), (60, 120)):
            y = x[(x.m >= 1020 + m0) & (x.m < 1020 + m1)]
            if len(y) == 0: continue
            y = y.iloc[0]; u = pd.DatetimeIndex([y.utc]); R.append(dict(c=c, am=am, dom=dom, minuto=f"{m0:03d}-{m1:03d}", vera=(y.ask / y.bid - 1) * 1e4, tab=float(spese.differenza(c, u)[0] - spese.RICARICO) * 1e4, salto_bid=(y.bid / p.bid - 1) * 1e4, salto_med=(y.med / p.med - 1) * 1e4))
r = pd.DataFrame(R); r["tipo"] = np.where(r.dom, "domenica", "altri giorni"); r["err"] = r.vera - r.tab; r["giu"] = np.where(r.salto_bid < 0, "salto in giù", "salto in su")
print("file usati", r.groupby(["c", "am"]).ngroups); print(r.groupby(["tipo", "minuto"])[["vera", "tab", "salto_bid", "salto_med"]].mean().round(2).join(r.groupby(["tipo", "minuto"]).size().rename("n")).to_string())
print("errore (vera meno tabella) secondo il verso del salto in prezzo di vendita"); print(r.groupby(["tipo", "minuto", "giu"])["err"].agg(["mean", "median", "size"]).unstack().round(2).to_string())
q = r[(r.tipo == "domenica") & (r.minuto.isin(["000-001", "001-005"])) & (r.salto_bid < -10)]; print("domenica, primi 5 minuti, salto sotto -10 punti base: errore medio", q.err.mean().round(2), "casi", len(q), "salto in vendita", q.salto_bid.mean().round(1), "salto vero del prezzo medio", q.salto_med.mean().round(1))
