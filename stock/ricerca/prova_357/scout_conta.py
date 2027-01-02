"""Prova 357: conteggio dei casi coi filtri delle regole (nessun rendimento)."""
import gzip, zipfile, io, re
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p357/tmp")
a = pd.read_parquet(QUI / "candidati.parquet")
a = a[a.sim != ""].copy()
a["mese"] = a.giorno.dt.to_period("M")
passi = dict(candidati=len(a), senza_barre=0, gia_quotata=0, tardi=0, presto=0, quotazione_nuova=0)
R = []
for m, x in a.groupby("mese"):
    b = pd.read_parquet(QUI / f"barre_{m}.parquet")
    b = b[b.v > 0]
    b["g"] = pd.to_datetime(b.g)
    G = {s: y.sort_values("g") for s, y in b.groupby("sim")}
    for r in x.itertuples():
        y = G.get(r.sim)
        if y is None:
            passi["senza_barre"] += 1
            continue
        if (y.g < r.giorno - pd.Timedelta(5, "D")).any():
            passi["gia_quotata"] += 1
            continue
        primo = y.g.iloc[0]
        if primo > r.giorno + pd.Timedelta(45, "D"):
            passi["tardi"] += 1
            continue
        if primo < pd.Timestamp("2016-02-01"):
            passi["presto"] += 1
            continue
        passi["quotazione_nuova"] += 1
        z = y.iloc[:5]
        if len(z) < 5:
            continue
        R.append(dict(cik=r.cik, nome=r.nome, sim=r.sim, otto=r.giorno, primo=primo, quinto=z.g.iloc[-1], chiusura1=z.c.iloc[0], chiusura5=z.c.iloc[-1],
                      dol=float(np.median(z.v * z.vw)) / 1e6, file=r.file))
e = pd.DataFrame(R)
e.to_parquet(QUI / "eventi.parquet", index=False)
print(passi)
veicolo = e.nome.str.contains(r"ACQUISITION|CAPITAL CORP [IVX]+|BLANK CHECK", case=False, regex=True)
print("con 5 sedute", len(e), "| veicoli dal nome", int(veicolo.sum()))
e = e[~veicolo]
for soglia_p, soglia_d in ((3, 1.0), (3, 2.0), (5, 1.0)):
    u = e[(e.chiusura5 >= soglia_p) & (e.dol >= soglia_d)]
    print("prezzo", soglia_p, "milioni", soglia_d, "tot", len(u), u.groupby(u.primo.dt.year).size().to_dict())
u = e[(e.chiusura5 >= 3) & (e.dol >= 1.0)]
u.to_parquet(QUI / "universo.parquet", index=False)
for r in u.sample(10, random_state=357).sort_values("primo").itertuples():
    print(r.sim, r.cik, str(r.otto)[:10], str(r.primo)[:10], round(r.chiusura1, 2), round(r.dol, 1), r.nome[:38])
