"""Depositi della SEC di TUTTE le società (anche uscite dalla borsa), fino al 31/12/2024, per le prove 72 e 79.
Fonte gratuita: https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip (circa 1,6 GB, cancellato a fine lettura).
Tiene: 8-K con la voce 3.01, 10-12B, S-1, 424B1, 424B4, 25-NSE, 25, 10-K, 10-Q, 15-12B, 15-12G (e le correzioni «/A»).
Uso: python3 -m stock.ricerca.scarica_depositi   ->  dati/depositi_sec/depositi.parquet e società.parquet"""
import json, re, zipfile
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.vault import FINE_SVILUPPO

D = Path(__file__).parent / "dati" / "depositi_sec"; ZIP = D / "submissions.zip"
URL = "https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}; NY = "America/New_York"
MODULI = {"10-12B", "S-1", "424B1", "424B4", "25-NSE", "25", "10-K", "10-Q", "15-12B", "15-12G"}


def tieni(modulo, voci):
    base = modulo[:-2] if modulo.endswith("/A") else modulo
    return base in MODULI or (base == "8-K" and "3.01" in (voci or "").split(","))


def limite():
    """Primo istante del 1/1/2025 a New York, in ora universale: da lì in poi non si salva niente."""
    return (FINE_SVILUPPO + pd.Timedelta(days=1)).tz_localize(NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S")


def scarica():
    D.mkdir(parents=True, exist_ok=True)
    if ZIP.exists(): return
    with requests.get(URL, headers=UA, stream=True, timeout=300) as r:
        r.raise_for_status()
        with open(D / "parziale", "wb") as f:
            for c in r.iter_content(1 << 20): f.write(c)
    (D / "parziale").rename(ZIP); print("scaricato", ZIP.stat().st_size, flush=True)


def leggi():
    R, S, fine = [], [], limite()
    with zipfile.ZipFile(ZIP) as z:
        for n in z.namelist():
            m = re.match(r"CIK(\d{10})(-submissions-\d+)?\.json$", n)
            if not m: continue
            cik, testo = int(m.group(1)), z.read(n)
            if b"10-12B" not in testo and b"3.01" not in testo and b"25-NSE" not in testo and b"10-K" not in testo: continue
            j = json.loads(testo)
            if not m.group(2):
                S.append((cik, j.get("name") or "", str(j.get("sic") or ""), ",".join(x for x in (j.get("tickers") or []) if x))); j = j["filings"]["recent"]
            vuote = [""] * len(j["form"])
            for acc, form, voci, t, doc in zip(j["accessionNumber"], j["form"], j.get("items") or vuote, j["acceptanceDateTime"], j.get("primaryDocument") or vuote):
                if t and t[:19] < fine and t[:4] >= "2014" and tieni(form, voci): R.append((cik, form, voci or "", acc, t[:19], doc or ""))
    d = pd.DataFrame(R, columns=["cik", "form", "voci", "acc", "utc", "documento"]).drop_duplicates(["cik", "acc", "form"]); d["utc"] = pd.to_datetime(d.utc)
    d.sort_values(["cik", "utc"]).to_parquet(D / "depositi.parquet"); pd.DataFrame(S, columns=["cik", "nome", "settore", "simboli_oggi"]).to_parquet(D / "societa.parquet")
    print("società", len(S), "depositi", len(d), d.utc.min(), d.utc.max(), d.form.value_counts().to_dict(), flush=True)


if __name__ == "__main__":
    scarica(); leggi(); ZIP.unlink(); print("finito")
