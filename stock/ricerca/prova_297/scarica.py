"""Prova 297: moduli 3-4-5 (solo codice F, moduli «4») 2015q1-2024q4 e spesa per paga in azioni (frames XBRL). Gli zip si cancellano appena letti.
Uso: python3 -m stock.ricerca.prova_297.scarica"""
import json, time, zipfile
from pathlib import Path
import pandas as pd, requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p297"); UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
ZIP = "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{}_form345.zip"
FRAME = "https://data.sec.gov/api/xbrl/frames/us-gaap/{}/USD/CY{}.json"
ultimo = [0.0]


def prendi(url, vuoto_ok=False):
    for k in range(6):
        time.sleep(max(0, 2.0 - (time.time() - ultimo[0]))); ultimo[0] = time.time()
        r = requests.get(url, headers=UA, timeout=300)
        if r.ok: return r
        if r.status_code == 404 and vuoto_ok: return None
        time.sleep(10 * (k + 1))
    r.raise_for_status()


def leggi(z, nome, col):
    return pd.read_csv(z.open(nome), sep="\t", usecols=col, dtype=str, keep_default_na=False, quoting=3, encoding="utf-8", encoding_errors="replace")


def moduli(t):
    f = D / f"f_{t}.parquet"
    if f.exists(): return
    zf = D / f"{t}.zip"; zf.write_bytes(prendi(ZIP.format(t)).content)
    with zipfile.ZipFile(zf) as z:
        s = leggi(z, "SUBMISSION.tsv", ["ACCESSION_NUMBER", "FILING_DATE", "ISSUERCIK", "DOCUMENT_TYPE"])
        o = leggi(z, "REPORTINGOWNER.tsv", ["ACCESSION_NUMBER", "RPTOWNERCIK"])
        n = leggi(z, "NONDERIV_TRANS.tsv", ["ACCESSION_NUMBER", "TRANS_CODE", "TRANS_DATE"])
    zf.unlink()
    n = n[n.TRANS_CODE == "F"][["ACCESSION_NUMBER", "TRANS_DATE"]].drop_duplicates()
    n = n.merge(s[s.DOCUMENT_TYPE == "4"], on="ACCESSION_NUMBER").merge(o, on="ACCESSION_NUMBER")
    d = pd.DataFrame({"acc": n.ACCESSION_NUMBER, "deposito": pd.to_datetime(n.FILING_DATE, format="%d-%b-%Y", errors="coerce"),
                      "giorno": pd.to_datetime(n.TRANS_DATE, format="%d-%b-%Y", errors="coerce"), "cik": n.ISSUERCIK.astype("int64"), "persona": n.RPTOWNERCIK.astype("int64")})
    assert d.deposito.notna().mean() > .99 and d.giorno.notna().mean() > .99, t
    d = d[d.deposito <= "2024-12-31"].dropna(); d.to_parquet(f, index=False); print(t, len(d), flush=True)


def spese():
    f = D / "spesa.parquet"
    if f.exists(): return
    R = []
    for voce, pri in (("ShareBasedCompensation", 0), ("AllocatedShareBasedCompensationExpense", 1)):
        for y in range(2014, 2024):
            r = prendi(FRAME.format(voce, y), vuoto_ok=True)
            if r is None: print("manca", voce, y); continue
            for x in r.json()["data"]: R.append((x["cik"], y, x["end"], x["val"], pri))
    d = pd.DataFrame(R, columns=["cik", "cornice", "fine", "val", "pri"]); d["fine"] = pd.to_datetime(d.fine); d.to_parquet(f, index=False)
    print("spesa", len(d), d.cik.nunique())


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    spese()
    for t in [f"{y}q{q}" for y in range(2015, 2025) for q in (1, 2, 3, 4)]: moduli(t)
    print("FINITO", len(list(D.glob("f_*.parquet"))))
