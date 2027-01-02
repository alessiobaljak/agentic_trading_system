"""Prova 071: i quattro controlli sui dati scritti nelle regole. Non legge prezzi."""
import json
import random
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
from segnale import COLONNE, VALUTE, calendario_entrate, rapporti, segnali

t = rapporti()
c1 = t[t.d.dt.year.between(2016, 2024)].groupby([t.d.dt.year, "v"]).size().unstack()[VALUTE]
print("1. minimo rapporti per valuta e anno:", int(c1.min().min()), "massimo:", int(c1.max().max()))
print("   doppioni valuta-data:", int(t.duplicated(["v", "d"]).sum()), "valori mancanti:", int(t.isna().sum().sum()))

campi = ["open_interest_all"] + [x for a, b, _ in COLONNE.values() for x in (a, b)]
rng = random.Random(71); diversi = righe = 0
for anno, g in t.sort_values(["d", "v"]).groupby(t.d.dt.year):
    for i in rng.sample(list(g.index), 3):
        r = g.loc[i]
        q = {"$select": ",".join(campi), "$where": f"cftc_contract_market_code='{r.cftc_contract_market_code}' and report_date_as_yyyy_mm_dd='{r.d.date()}T00:00:00.000'"}
        url = "https://publicreporting.cftc.gov/resource/gpe5-46if.json?" + urllib.parse.urlencode(q)
        x = json.load(urllib.request.urlopen(url, timeout=60)); righe += 1
        diversi += int(len(x) != 1 or any(float(x[0][k]) != float(r[k]) for k in campi))
        time.sleep(1)
print("2. righe richieste di nuovo:", righe, "diverse:", diversi)

e = calendario_entrate(); e = e[(e.entrata.dt.year >= 2016) & (e.entrata.dt.year <= 2024)]
ore = lambda col: (e.entrata - e[col]).dt.total_seconds() / 3600
print("3. entrate prima della pubblicazione (feste comprese):", int((ore("pubblicazione") < 0).sum()), "minimo ore:", ore("pubblicazione").min())
print("   ore minime dal venerdì ordinario:", ore("ordinaria").min(), "sotto 40:", int((ore("ordinaria") < 40).sum()), "entrate doppie:", int(e.entrata.duplicated().sum()))
z = segnali("A").reindex(e.rapporto)
print("4. entrate 2016-2024:", len(e), "senza segnale:", int((e.senza.values | z.isna().any(axis=1).values).sum()), "di cui per ritardo:", int(e.senza.sum()))
e.assign(ore=(e.entrata - e.pubblicazione).dt.total_seconds() / 3600).to_csv(QUI / "calendario_entrate.csv", index=False)
print("giorni della settimana dei rapporti:", t.d.dt.day_name().value_counts().to_dict())
