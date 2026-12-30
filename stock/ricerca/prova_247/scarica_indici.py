"""Indici trimestrali della SEC: tiene solo i moduli delle fusioni (425, S-4, F-4, DEFM14A, PREM14A). Al massimo 1 richiesta al secondo."""
import gzip, re, time
from pathlib import Path
import pandas as pd, requests
D = Path(__file__).resolve().parents[1] / "dati" / "p247"; UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
TIENI = ("425", "S-4", "S-4/A", "F-4", "F-4/A", "DEFM14A", "PREM14A", "DEFM14C")
D.mkdir(parents=True, exist_ok=True); R = []
for a in range(2016, 2025):
    for q in range(1, 5):
        r = requests.get(f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/form.gz", headers=UA, timeout=120); r.raise_for_status(); time.sleep(1.2)
        for l in gzip.decompress(r.content).decode("latin-1").splitlines():
            if not l.startswith(TIENI): continue
            m = re.match(r"^(\S+)\s+(.*?)\s+(\d+)\s+(\d{4}-\d\d-\d\d)\s+(edgar/\S+)", l)
            if m and m.group(1) in TIENI: R.append(m.groups())
d = pd.DataFrame(R, columns=["form", "nome", "cik", "data", "file"]); d["cik"] = d.cik.astype(int); d["acc"] = d.file.str.split("/").str[-1].str[:-4]
d.to_parquet(D / "indice.parquet"); print(len(d), d.form.value_counts().to_dict())
print(d[d.form == "425"].groupby(d.data.str[:4]).acc.nunique().to_dict())
