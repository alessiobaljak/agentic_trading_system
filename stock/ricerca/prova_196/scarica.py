"""Prova 196: «Insider Transactions Data Sets» della SEC, 2016q3-2024q4, solo operazioni P e S su azioni. Uno zip alla volta, poi cancellato.
Uso: python3 -m stock.ricerca.prova_196.scarica"""
import time, zipfile
from pathlib import Path
import pandas as pd, requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p196/ins"); UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
URL = "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{}_form345.zip"


def leggi(z, nome, col):
    return pd.read_csv(z.open(nome), sep="\t", usecols=col, dtype=str, keep_default_na=False, quoting=3, encoding="utf-8", encoding_errors="replace")


def uno(t):
    f = D / f"{t}.parquet"
    if f.exists(): return
    zf = D / f"{t}.zip"
    for k in range(4):
        r = requests.get(URL.format(t), headers=UA, timeout=300)
        if r.ok: break
        time.sleep(5 * (k + 1))
    r.raise_for_status(); zf.write_bytes(r.content)
    with zipfile.ZipFile(zf) as z:
        s = leggi(z, "SUBMISSION.tsv", ["ACCESSION_NUMBER", "FILING_DATE", "ISSUERCIK", "DOCUMENT_TYPE"])
        o = leggi(z, "REPORTINGOWNER.tsv", ["ACCESSION_NUMBER", "RPTOWNERCIK"])
        n = leggi(z, "NONDERIV_TRANS.tsv", ["ACCESSION_NUMBER", "TRANS_CODE", "TRANS_DATE", "TRANS_PRICEPERSHARE"])
    zf.unlink()
    n = n[n.TRANS_CODE.isin(["P", "S"])].merge(s, on="ACCESSION_NUMBER").merge(o, on="ACCESSION_NUMBER")
    d = pd.DataFrame({"deposito": pd.to_datetime(n.FILING_DATE, format="%d-%b-%Y", errors="coerce"), "giorno": pd.to_datetime(n.TRANS_DATE, format="%d-%b-%Y", errors="coerce"),
                      "cik": n.ISSUERCIK.astype("int64"), "persona": n.RPTOWNERCIK.astype("int64"), "codice": n.TRANS_CODE, "prezzo": pd.to_numeric(n.TRANS_PRICEPERSHARE, errors="coerce"), "modulo": n.DOCUMENT_TYPE})
    assert d.deposito.notna().mean() > .99, t
    d = d[d.deposito <= "2024-12-31"]; d.to_parquet(f); print(t, len(d), d.deposito.min().date(), d.deposito.max().date(), flush=True)


if __name__ == "__main__":
    for t in [f"{y}q{q}" for y in range(2016, 2025) for q in (1, 2, 3, 4)][2:]: uno(t); time.sleep(1)
    print("FINITO", len(list(D.glob("*.parquet"))))
