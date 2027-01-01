"""Punto 1, secondo controllo: settimane fra i due cambi d'ora, eventi noti al minuto, ora mancante di fine marzo. python3 -m forex.revisioni.repro.strumenti_ora2"""
import numpy as np, pandas as pd
from pathlib import Path
D = Path("forex/ricerca/dati/minuti")
def leggi(c, a): return pd.read_parquet(D / f"{c}_{a}.parquet")
def cambio(anno):
    us = pd.date_range(f"{anno}-03-01", f"{anno}-03-31"); us = us[us.dayofweek == 6]; n = pd.date_range(f"{anno}-11-01", f"{anno}-11-30"); o = pd.date_range(f"{anno}-10-01", f"{anno}-10-31")
    return us[1], us[-1], o[o.dayofweek == 6][-1], n[n.dayofweek == 6][0]
righe = []
for a in range(2016, 2025):
    u, e, eo, uo = cambio(a); z = []
    for c in ("EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD"):
        d = leggi(c, a); r = np.log(d.c / d.o).abs() * 1e4; ny = d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); ld = d.index.tz_localize("UTC").tz_convert("Europe/London").tz_localize(None)
        z.append(pd.DataFrame({"r": r.to_numpy(), "g": ny.normalize(), "m": ny.hour * 60 + ny.minute, "ml": ld.hour * 60 + ld.minute}))
    z = pd.concat(z)
    for nome, i, f in (("marzo", u, e), ("autunno", eo, uo)):
        k = z[(z.g >= i) & (z.g < f)]; p = k.groupby("m").r.mean(); pl = k.groupby("ml").r.mean(); b = k.r.mean()
        righe.append(dict(anno=a, fase=nome, **{f"NY{h}": p.get(m, np.nan) / b for h, m in (("7:30", 450), ("8:30", 510), ("9:30", 570), ("14:00", 840), ("13:00", 780), ("15:00", 900))},
                          **{f"Londra{h}": pl.get(m, np.nan) / b for h, m in (("6:59", 419), ("8:00", 480), ("15:00", 900), ("16:00", 960), ("17:00", 1020))}))
print("mossa del minuto divisa per la mossa media, settimane fra i due cambi d'ora\n", pd.DataFrame(righe).round(1).to_string(index=False))
print("eventi noti (ora di Greenwich): minuto con la mossa più grande")
for c, g, nota in (("GBPUSD", "2016-10-06 22:00/2016-10-07 01:00", "crollo sterlina 23:07"), ("USDJPY", "2019-01-02 21:00/2019-01-03 00:00", "crollo yen 22:35"), ("USDJPY", "2024-07-31 00:00/2024-07-31 08:00", "Giappone"),
                   ("USDJPY", "2024-07-11 10:00/2024-07-11 16:00", "inflazione USA 12:30"), ("EURUSD", "2022-07-21 10:00/2022-07-21 14:00", "BCE 12:15"), ("EURUSD", "2018-06-14 10:00/2018-06-14 14:00", "BCE 11:45"),
                   ("GBPUSD", "2022-11-03 10:00/2022-11-03 15:00", "Banca d'Inghilterra 12:00 (fra i cambi)"), ("GBPUSD", "2018-11-01 10:00/2018-11-01 15:00", "idem 12:00"), ("USDCAD", "2017-07-12 12:00/2017-07-12 16:00", "Canada 14:00"),
                   ("EURUSD", "2017-03-15 16:00/2017-03-15 20:00", "Fed 18:00 (fra i cambi)"), ("EURUSD", "2022-03-16 16:00/2022-03-16 20:00", "Fed 18:00 (fra i cambi)"), ("EURUSD", "2019-03-20 16:00/2019-03-20 20:00", "Fed 18:00 (fra i cambi)"), ("EURUSD", "2021-03-17 16:00/2021-03-17 20:00", "Fed 18:00 (fra i cambi)"), ("EURUSD", "2024-03-20 16:00/2024-03-20 20:00", "Fed 18:00 (fra i cambi)")):
    i, f = g.split("/"); d = leggi(c, i[:4]).loc[i:f]; r = np.log(d.h / d.l); t = r.nlargest(3); print(f"{c} {nota:45s}", [f"{x:%d %H:%M} {v*1e4:.0f}pb" for x, v in t.items()])
print("domenica di fine marzo: prima candela (New York)")
for a in range(2016, 2025):
    e = cambio(a)[1]; x = []
    for c in ("EURUSD", "GBPUSD", "USDJPY"):
        d = leggi(c, a); ny = d.index.tz_localize("UTC").tz_convert("America/New_York"); k = ny[(ny.tz_localize(None).normalize() == e)]; x.append(f"{k[0]:%H:%M}" if len(k) else "-")
    o = cambio(a)[2]; y = []
    for c in ("EURUSD", "GBPUSD", "USDJPY"):
        d = leggi(c, a); ny = d.index.tz_localize("UTC").tz_convert("America/New_York"); k = ny[(ny.tz_localize(None).normalize() == o)]; y.append(f"{k[0]:%H:%M}" if len(k) else "-")
    print(a, e.date(), x, o.date(), y)
