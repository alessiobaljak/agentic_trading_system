"""V3: dai dati della SEC sui moduli 4 (2015q4-2024q4) si tengono solo le operazioni P e S di dirigenti e consiglieri delle società della V1. Lo zip si cancella subito."""
import io, zipfile
from pathlib import Path
import pandas as pd
from sec import prendi

P = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p300"); QUI = Path(__file__).parent
URL = "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{}_form345.zip"


def leggi(z, nome, col):
    return pd.read_csv(z.open(nome), sep="\t", usecols=col, dtype=str, keep_default_na=False, quoting=3, encoding="utf-8", encoding_errors="replace")


def main():
    c = pd.read_csv(QUI / "eventi.csv"); cik = set(c[c.tema == 1].cik)
    R = []
    for q in pd.period_range("2015Q4", "2024Q4", freq="Q"):
        t = f"{q.year}q{q.quarter}"
        z = zipfile.ZipFile(io.BytesIO(prendi(URL.format(t), timeout=300).content))
        s = leggi(z, "SUBMISSION.tsv", ["ACCESSION_NUMBER", "FILING_DATE", "ISSUERCIK", "DOCUMENT_TYPE"])
        s = s[s.ISSUERCIK.astype("int64").isin(cik) & (s.DOCUMENT_TYPE == "4")]
        o = leggi(z, "REPORTINGOWNER.tsv", ["ACCESSION_NUMBER", "RPTOWNER_RELATIONSHIP"])
        o = o[o.RPTOWNER_RELATIONSHIP.str.contains("Officer|Director", case=False)].drop_duplicates("ACCESSION_NUMBER")
        n = leggi(z, "NONDERIV_TRANS.tsv", ["ACCESSION_NUMBER", "TRANS_CODE", "TRANS_DATE", "TRANS_SHARES"])
        n = n[n.TRANS_CODE.isin(["P", "S"])].merge(s, on="ACCESSION_NUMBER").merge(o[["ACCESSION_NUMBER"]], on="ACCESSION_NUMBER")
        R.append(pd.DataFrame({"cik": n.ISSUERCIK.astype("int64"), "depositato": pd.to_datetime(n.FILING_DATE, format="%d-%b-%Y", errors="coerce"),
                               "giorno": pd.to_datetime(n.TRANS_DATE, format="%d-%b-%Y", errors="coerce"), "codice": n.TRANS_CODE,
                               "azioni": pd.to_numeric(n.TRANS_SHARES, errors="coerce")}))
    d = pd.concat(R); d = d[d.depositato <= "2024-12-31"]
    d.to_csv(P / "insider.csv", index=False)
    print("operazioni", len(d), "società", d.cik.nunique(), "di", len(cik))


if __name__ == "__main__":
    main()
