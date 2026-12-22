"""Prova 151: l'ora di `acceptanceDateTime` e' in UTC o in ora di New York? Due controlli (nessun rendimento).
1) Regola della SEC: un 8-K accettato dopo le 17:30 di New York prende la data del giorno lavorativo dopo. Si contano le violazioni nelle due letture.
2) Pagine dei singoli depositi («Accepted», che e' in ora di New York) per 24 moduli a caso di anni diversi (seme 151) piu' 4 casi noti.
Lancio: python3 -W ignore -m stock.ricerca.prova_151.controllo_ora
"""
import gzip
import json
import re

import numpy as np
import pandas as pd

from stock.ricerca.prova_151 import scarica as sc


def leggi():
    righe = []
    for f in sorted((sc.DATI / "moduli").glob("*.json.gz")):
        try:
            j = json.loads(gzip.open(f, "rt").read())
        except (ValueError, EOFError):      # file ancora in scrittura
            continue
        righe += [(j["cik"], m[0], m[1], m[2], m[3]) for m in j["moduli"]]
    return pd.DataFrame(righe, columns=["cik", "form", "acc", "deposito", "numero"])


def main():
    d = leggi()
    t = pd.to_datetime(d["acc"], utc=True)
    dep = pd.to_datetime(d["deposito"])
    for nome, ora in (("UTC -> New York", t.dt.tz_convert(sc.NY).dt.tz_localize(None)), ("gia' New York", t.dt.tz_localize(None))):
        h = ora.dt.hour + ora.dt.minute / 60
        stesso = ora.dt.normalize() == dep
        feriale = ora.dt.weekday < 5
        viol = (feriale & (h < 17.5) & ~stesso) | (feriale & (h > 17.55) & stesso)
        fuori = (h < 6) | (h > 22.2)
        print(f"{nome}: moduli {len(d)}, data di deposito incoerente {viol.mean()*100:.2f}%, accettati fuori 6:00-22:00 {fuori.mean()*100:.2f}%")

    rng = np.random.default_rng(151)
    d["anno"] = dep.dt.year
    campione = d[(d["form"].isin(["8-K", "6-K"])) & (d["anno"] >= 2016)].groupby("anno").sample(3, random_state=151).head(27)
    noti = d[((d["cik"] == 320193) & (d["deposito"] == "2024-02-01")) | ((d["cik"] == 1326801) & (d["deposito"] == "2022-02-02"))
             | ((d["cik"] == 1065280) & (d["deposito"] == "2022-04-19")) | ((d["cik"] == 1045810) & (d["deposito"] == "2023-05-24"))]
    righe = []
    for r in pd.concat([campione, noti.drop_duplicates(["cik", "deposito"])]).itertuples():
        u = f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{r.numero.replace('-', '')}/{r.numero}-index.htm"
        x = sc.sec(u, pausa=0.6)
        pagina = re.findall(r'Accepted</div>\s*<div class="info">([^<]*)', x.text)[0] if x is not None else ""
        ny = pd.Timestamp(r.acc).tz_convert(sc.NY).strftime("%Y-%m-%d %H:%M:%S")
        righe.append((r.cik, r.form, r.deposito, r.acc, ny, pagina, ny == pagina, r.acc[:19].replace("T", " ") == pagina))
    o = pd.DataFrame(righe, columns=["cik", "form", "deposito", "acceptanceDateTime", "letto_come_UTC", "pagina_Accepted", "uguale_UTC", "uguale_NY"])
    o.to_csv(sc.QUI / "risultati" / "controllo_ora.csv", index=False)
    print("pagine", len(o), "uguali leggendo UTC", int(o["uguale_UTC"].sum()), "uguali leggendo New York", int(o["uguale_NY"].sum()))
    print(o[~o["uguale_UTC"]][["cik", "form", "deposito", "acceptanceDateTime", "pagina_Accepted"]].head(8).to_string(index=False))


if __name__ == "__main__":
    main()
