"""Prova 307: archivi SEC «Insider Transactions Data Sets» 2012-2024 -> dati/p307/<anno>q<n>.parquet (solo le colonne che servono), archivi cancellati.
Una richiesta ogni 2 secondi. Uso: python3 -m stock.ricerca.prova_307.scarica"""
import io, time, zipfile
from pathlib import Path
import pandas as pd, requests

D = Path(__file__).resolve().parent.parent / "dati" / "p307"
URL = "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{}_form345.zip"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}


def leggi(z, nome, col):
    with z.open(nome) as f:
        return pd.read_csv(f, sep="\t", dtype=str, usecols=col, quoting=3, on_bad_lines="skip")


def uno(q):
    fuori = D / f"{q}.parquet"
    if fuori.exists(): return
    time.sleep(2)
    r = requests.get(URL.format(q), headers=UA, timeout=300); r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        s = leggi(z, "SUBMISSION.tsv", ["ACCESSION_NUMBER", "FILING_DATE", "DOCUMENT_TYPE", "ISSUERCIK", "ISSUERNAME"])
        o = leggi(z, "REPORTINGOWNER.tsv", ["ACCESSION_NUMBER", "RPTOWNERCIK"])
        t = leggi(z, "NONDERIV_TRANS.tsv", ["ACCESSION_NUMBER", "TRANS_DATE", "TRANS_CODE"])
    s["FILING_DATE"] = pd.to_datetime(s.FILING_DATE, format="%d-%b-%Y", errors="coerce")
    t = t[t.TRANS_CODE.isin(["S", "P"])].copy(); t["TRANS_DATE"] = pd.to_datetime(t.TRANS_DATE, format="%d-%b-%Y", errors="coerce")
    b = o.merge(s, on="ACCESSION_NUMBER")                      # un rigo per (modulo, socio)
    b = b.merge(t.drop_duplicates(), on="ACCESSION_NUMBER", how="left")
    b = b[["ACCESSION_NUMBER", "FILING_DATE", "DOCUMENT_TYPE", "ISSUERCIK", "ISSUERNAME", "RPTOWNERCIK", "TRANS_DATE", "TRANS_CODE"]].drop_duplicates()
    b.to_parquet(fuori, index=False, compression="zstd")


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    for a in range(2012, 2025):
        for k in (1, 2, 3, 4): uno(f"{a}q{k}")
        print(a, "fatto", flush=True)
    print("MB", round(sum(f.stat().st_size for f in D.glob("*.parquet")) / 1e6))
