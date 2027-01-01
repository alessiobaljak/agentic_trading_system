"""Prova 331: riscarica dalla SEC le righe di codice G con il verso (acquisto o cessione) e il tipo di modulo, che conta.py non aveva preso. Solo depositi 2016-2024, nessun rendimento."""
import io
import time
import zipfile
from pathlib import Path

import pandas as pd
import requests

OUT = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p331/regali.parquet")
H = {"User-Agent": "ricerca-azioni contatto@example.com"}
URL = "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{a}q{t}_form345.zip"

tutto = []
for a in range(2016, 2025):
    for t in range(1, 5):
        r = requests.get(URL.format(a=a, t=t), headers=H, timeout=120)
        time.sleep(2)
        r.raise_for_status()
        z = zipfile.ZipFile(io.BytesIO(r.content))
        leggi = lambda n, c: pd.read_csv(z.open(n), sep="\t", usecols=c, dtype=str)
        s = leggi("SUBMISSION.tsv", ["ACCESSION_NUMBER", "FILING_DATE", "ISSUERCIK", "DOCUMENT_TYPE"])
        n = leggi("NONDERIV_TRANS.tsv", ["ACCESSION_NUMBER", "TRANS_DATE", "TRANS_CODE", "TRANS_SHARES", "TRANS_ACQUIRED_DISP_CD"])
        o = leggi("REPORTINGOWNER.tsv", ["ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNER_RELATIONSHIP"])
        o = o.groupby("ACCESSION_NUMBER").agg(chi=("RPTOWNERCIK", "first"), ruolo=("RPTOWNER_RELATIONSHIP", lambda x: ",".join(x.fillna("")))).reset_index()
        tutto.append(n[n.TRANS_CODE == "G"].merge(s, on="ACCESSION_NUMBER").merge(o, on="ACCESSION_NUMBER", how="left"))
g = pd.concat(tutto, ignore_index=True)
g["dep"] = pd.to_datetime(g.FILING_DATE, format="mixed")
g["fatto"] = pd.to_datetime(g.TRANS_DATE, format="mixed", errors="coerce")
g = g[(g.dep >= "2016-01-01") & (g.dep <= "2024-12-31")]
g.to_parquet(OUT, index=False)
print("righe", len(g), "verso", g.TRANS_ACQUIRED_DISP_CD.value_counts().to_dict(), "moduli", g.DOCUMENT_TYPE.value_counts().to_dict())
