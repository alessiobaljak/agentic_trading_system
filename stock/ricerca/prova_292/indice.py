"""Passo 1: indice trimestrale della SEC (form.idx) 2016-2024 -> righe 424B4. Una richiesta ogni 2 secondi; il file grezzo non si tiene."""
import re, time
from pathlib import Path
import pandas as pd, requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p292")
UA = {"User-Agent": "ricerca-azioni contatto@example.com", "Accept-Encoding": "gzip, deflate"}


def main():
    D.mkdir(parents=True, exist_ok=True); R = []
    for a in range(2016, 2025):
        for q in range(1, 5):
            time.sleep(2)
            r = requests.get(f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/form.idx", headers=UA, timeout=180); r.raise_for_status()
            for riga in r.content.decode("latin-1").splitlines():
                if riga.startswith("424B4 "):
                    m = re.match(r"424B4\s+(.*?)\s+(\d+)\s+(\d{4}-\d{2}-\d{2})\s+(\S+)\s*$", riga)
                    R.append((m.group(1), int(m.group(2)), m.group(3), m.group(4)))
            print(a, q, len(R), flush=True)
    pd.DataFrame(R, columns=["nome", "cik", "data", "file"]).drop_duplicates().to_parquet(D / "indice_424b4.parquet", index=False)


if __name__ == "__main__":
    main()
