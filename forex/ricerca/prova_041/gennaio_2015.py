"""Lettura a parte: il 15 gennaio 2015 sulle 28 coppie (fuori dall'esame)."""
import json
from pathlib import Path
import pandas as pd
from forex.ricerca.prova_041 import motore as mo

QUI = Path(__file__).parent
cal = pd.bdate_range("2015-01-02", "2015-01-30")
M = mo.Mercato(mo.G28, range(2014, 2016), cal, "2015-01-01", "2015-01-30")
out = {}
for v, ore in mo.VERSIONI.items():
    r = mo.conto(M, ore, mo.G28, minuto=True)
    g = pd.Timestamp("2015-01-15")
    chf = [o for o in r["op"] if "CHF" in o["c"] and pd.Timestamp(o["ti"], unit="m") <= g + pd.Timedelta(hours=22) and pd.Timestamp(o["tx"], unit="m") >= g]
    out[v] = dict(chiusura=float(r["serie"][g]), dentro=float(r["dentro"][g]), operazioni_col_franco=len(chf),
                  franco=[dict(coppia=o["c"], lato=o["lato"], netto=float(o["netto"]), motivo=o["motivo"]) for o in chf])
    with (QUI / "varianti.csv").open("a") as h:
        h.write(f"{pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%M:%S')},{v},{ore},gennaio-2015,finita,\n")
    print(v, round(out[v]["chiusura"], 4), round(out[v]["dentro"], 4), len(chf), [(a["coppia"], a["lato"], round(a["netto"], 4), a["motivo"]) for a in out[v]["franco"]][:8])
(QUI / "misure_2015.json").write_text(json.dumps(out, indent=1) + "\n")
