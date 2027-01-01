"""Condizione zero: su 30 lettere a caso, la data dell'elenco giornaliero contro quella scritta sul modulo. Seme fisso."""
import re, random
from pathlib import Path
import pandas as pd
from sec import prendi, righe_indice

QUI = Path(__file__).parent
rnd = random.Random(300)
giorni = list(pd.bdate_range("2016-01-04", "2024-12-31")); rnd.shuffle(giorni)
fuori = []
for g in giorni:
    if len(fuori) == 30:
        break
    r = prendi(f"https://www.sec.gov/Archives/edgar/daily-index/{g.year}/QTR{g.quarter}/form.{g:%Y%m%d}.idx")
    if r is None:
        continue
    righe = righe_indice(r.text)
    modulo = "UPLOAD" if len(fuori) % 2 == 0 else "CORRESP"
    scelte = [x for x in righe if x[0] == modulo]
    if not scelte:
        continue
    m, nome, cik, scritta, file = rnd.choice(scelte)
    t = prendi("https://www.sec.gov/Archives/" + file).text
    testa = re.search(r"<SEC-DOCUMENT>\S+ : (\d{8})", t)
    filed = re.search(r"FILED AS OF DATE:\s+(\d{8})", t)
    fuori.append(dict(giorno_elenco=f"{g:%Y%m%d}", modulo=m, cik=cik, data_modulo=scritta,
                      data_testata=testa.group(1) if testa else "", data_depositata=filed.group(1) if filed else "", file=file))
d = pd.DataFrame(fuori)
d["ritardo"] = (pd.to_datetime(d.giorno_elenco) - pd.to_datetime(d.data_modulo)).dt.days
d.to_csv(QUI / "condizione_zero.csv", index=False)
for m, x in d.groupby("modulo"):
    print(m, "n", len(x), "uguali", int((x.ritardo == 0).sum()), "ritardo min/mediano/max", x.ritardo.min(), x.ritardo.median(), x.ritardo.max(),
          "testata=elenco", int((x.data_testata == x.giorno_elenco).sum()), "depositata=scritta", int((x.data_depositata == x.data_modulo).sum()))
