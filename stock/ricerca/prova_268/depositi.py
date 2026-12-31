"""Prova 268: elenco dei depositi SEC di SPDR Series Trust (CIK 1064642) utili, con data di deposito. Nessun prezzo.
Uso: python3 -m stock.ricerca.prova_268.depositi"""
import json, time
from pathlib import Path
import pandas as pd, requests

Q = Path(__file__).parent; P = Q.parent / "dati" / "p268"; FINE = "2024-12-31"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
TIPI = ("N-Q", "N-CSR", "N-CSRS", "N-Q/A", "N-CSR/A", "N-CSRS/A")
_ultimo = [0.0]


def chiedi(u, binario=False):
    """Al massimo 2 richieste al secondo."""
    for _ in range(5):
        time.sleep(max(0.0, 0.6 - (time.time() - _ultimo[0]))); r = requests.get(u, headers=UA, timeout=180); _ultimo[0] = time.time()
        if r.status_code in (429, 503): time.sleep(60); continue
        r.raise_for_status(); return r.content if binario else r.text
    raise RuntimeError("SEC non risponde " + u)


def main():
    P.mkdir(parents=True, exist_ok=True)
    j = json.loads(chiedi("https://data.sec.gov/submissions/CIK0001064642.json"))
    blocchi = [j["filings"]["recent"]] + [json.loads(chiedi("https://data.sec.gov/submissions/" + f["name"])) for f in j["filings"]["files"] if f["filingTo"] >= "2014-01-01"]
    d = pd.concat([pd.DataFrame(b) for b in blocchi])
    d = d[d.form.isin(TIPI) & (d.filingDate >= "2015-01-01") & (d.filingDate <= FINE)]
    d = d[["form", "filingDate", "reportDate", "accessionNumber", "primaryDocument", "size"]].sort_values("filingDate")
    d.to_csv(Q / "depositi.csv", index=False)
    print(d[["form", "filingDate", "reportDate", "size", "primaryDocument"]].to_string(index=False))


if __name__ == "__main__": main()
