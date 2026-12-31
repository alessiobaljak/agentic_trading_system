"""Prova 294: moduli 3/4/5 della SEC (file trimestrali 2014-2024). Tiene solo le colonne che servono e cancella lo zip. Una richiesta ogni 2 secondi.
Uso: python3 -m stock.ricerca.prova_294.scarica"""
import io, time, zipfile
from pathlib import Path
import pandas as pd, requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p294")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
URL = "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{}_form345.zip"
FINE = pd.Timestamp("2024-12-31")


def leggi(z, nome, col):
    n = next(x for x in z.namelist() if x.upper().endswith(nome))
    return pd.read_csv(z.open(n), sep="\t", usecols=col, dtype=str, keep_default_na=False, on_bad_lines="warn", quoting=3, encoding="utf-8", encoding_errors="replace")


def main():
    (D / "moduli").mkdir(parents=True, exist_ok=True)
    for a in range(2014, 2025):
        for q in range(1, 5):
            t = f"{a}q{q}"
            if (D / "moduli" / f"{t}_trans.parquet").exists():
                continue
            time.sleep(2)
            r = requests.get(URL.format(t), headers=UA, timeout=300); r.raise_for_status()
            with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                s = leggi(z, "SUBMISSION.TSV", ["ACCESSION_NUMBER", "FILING_DATE", "ISSUERCIK"])
                o = leggi(z, "REPORTINGOWNER.TSV", ["ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNER_RELATIONSHIP"])
                n = leggi(z, "NONDERIV_TRANS.TSV", ["ACCESSION_NUMBER", "TRANS_CODE"])
            s["data"] = pd.to_datetime(s.FILING_DATE, format="%d-%b-%Y")
            s = s[s.data <= FINE]
            d = o[o.RPTOWNER_RELATIONSHIP.str.contains("Director", case=False)].merge(s, on="ACCESSION_NUMBER")
            d = pd.DataFrame(dict(data=d.data, cik=d.ISSUERCIK.astype("int64"), persona=d.RPTOWNERCIK.astype("int64"), acc=d.ACCESSION_NUMBER))
            d.drop_duplicates(["data", "cik", "persona"]).drop(columns="acc").to_parquet(D / "moduli" / f"{t}_consiglieri.parquet", index=False)
            n = n[n.TRANS_CODE.isin(["P", "S"])].drop_duplicates()
            x = n.merge(d, left_on="ACCESSION_NUMBER", right_on="acc")[["data", "cik", "persona", "TRANS_CODE"]].drop_duplicates()
            x.to_parquet(D / "moduli" / f"{t}_trans.parquet", index=False)
            print(t, round(len(r.content) / 1e6), "MB", "consiglieri", len(d), "operazioni", len(x), flush=True)


if __name__ == "__main__":
    main()
