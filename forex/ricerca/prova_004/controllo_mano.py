"""Tre operazioni a caso (seme 4) rifatte a mano dai file grezzi, senza motore.py, e confrontate con spese.py. Stampa senza salvare prezzi."""
import json, random
from pathlib import Path
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta, timezone
import numpy as np, pandas as pd
from forex.ricerca import spese, dati

R = Path(__file__).parents[1]
tz = ZoneInfo("America/New_York")
tas = pd.read_csv(R / "tassi.csv", index_col=0, parse_dates=True)
dif = pd.read_csv(R / "differenze.csv")
EXX = {"EUR", "GBP", "AUD", "NZD"}
C15 = "USD EUR GBP JPY CHF AUD NZD CAD NOK SEK MXN ZAR PLN HUF CZK".split()
def tasso(v, g): return float(tas.loc[:g - pd.Timedelta(days=1), v].iloc[-1]) / 100      # noto il giorno prima
cal = [d for d in pd.bdate_range("2016-01-01", "2024-12-31") if (d.month, d.day) not in ((1, 1), (12, 25))]
primi = [d for i, d in enumerate(cal) if i == 0 or d.month != cal[i - 1].month]
rnd = random.Random(4); righe = []
for n, i in enumerate(sorted(rnd.sample(range(len(primi) - 1), 3))):
    d0, d1 = primi[i], primi[i + 1]
    su = sorted(C15, key=lambda v: (-tasso(v, d0), v))[:4]; giu = sorted(C15, key=lambda v: (tasso(v, d0), v))[:4]
    v = rnd.choice([x for x in su + giu if x != "USD"]); lv = 1 if v in su else -1
    p = v + "USD" if v in EXX else "USD" + v; lp = lv if v in EXX else -lv
    m = pd.concat([pd.read_parquet(R / f"dati/minuti/{p}_{a}.parquet") for a in sorted({d0.year, d1.year})])
    val, costo, ore = [], [], []
    for d in (d0, d1):
        u = datetime(d.year, d.month, d.day, 10, tzinfo=tz).astimezone(timezone.utc).replace(tzinfo=None)
        f = m.loc[u:u + timedelta(minutes=5)]
        if f.empty: raise SystemExit(f"manca il prezzo {p} {d.date()}")
        px = float(f["o"].iloc[0]); t = f.index[0]
        x = dif[(dif.coppia == p) & (dif.giorno == d.dayofweek) & (dif.ora == 10)].set_index("anno")["media"]
        s = max(float(x.get(d.year, 0)), float(x.median())) + 0.0001
        scarto = 0.00002 if v not in ("MXN", "ZAR", "PLN", "HUF", "CZK") else 0.0001
        assert abs(s - spese.differenza(p, [t])[0]) < 1e-12 and scarto == spese.scarto(p)
        assert px == float(dati.minuti(p, [d.year]).loc[t, "o"])
        val.append(px if v in EXX else 1 / px); costo.append(3 * (s / 2 + scarto)); ore.append(str(t))
    marg = 0.02 if v in ("MXN", "ZAR", "PLN", "HUF", "CZK") else 0.0075
    base, quota = p[:3], p[3:]; tot, notti, tot_sp = 0.0, 0, 0.0
    for g in pd.bdate_range(d0, d1 - pd.Timedelta(days=1)):
        k = 3 if g.dayofweek == (3 if p == "USDCAD" else 2) else 1
        tot += (lp * (tasso(base, g) - tasso(quota, g)) - marg) / 360 * k; notti += k
    tot_sp = float(spese.notte(p, pd.bdate_range(d0, d1 - pd.Timedelta(days=1)), lp).sum())
    assert abs(tot - tot_sp) < 1e-12
    pr = lv * (val[1] / val[0] - 1)
    righe.append(dict(coppia=p, lato_coppia=lp, entrata_utc=ore[0], uscita_utc=ore[1], prezzo=pr, spesa_entrata=costo[0], spesa_uscita=costo[1] * val[1] / val[0],
                      notti=notti, interessi_a_tasso_sul_valore_iniziale=tot, netto_circa=pr + tot - costo[0] - costo[1] * val[1] / val[0]))
pd.DataFrame(righe).to_csv(Path(__file__).with_name("controllo_mano.csv"), index=False, float_format="%.8f")
print(pd.DataFrame(righe).T.to_string()); print("confronto con spese.py e dati.py: uguale")
