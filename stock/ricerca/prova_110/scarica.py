"""Prova 110: scarica il file FINRA «Margin Statistics» in dati/ (xlsx grezzo + copia csv) e salva la data dello scarico.
Lancio: python3 -m stock.ricerca.prova_110.scarica   (non riscarica se la copia esiste)."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import io
import pandas as pd

QUI = Path(__file__).parent
DATI = QUI / "dati"
URL = "https://www.finra.org/sites/default/files/2021-03/margin-statistics.xlsx"
XLSX = DATI / "p110_finra_margine.xlsx"
CSV = DATI / "p110_finra_margine.csv"
DATA = DATI / "p110_finra_margine_scarico.txt"


def scarica() -> None:
    if CSV.exists():
        return
    import requests
    DATI.mkdir(parents=True, exist_ok=True)
    r = requests.get(URL, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    XLSX.write_bytes(r.content)
    d = pd.read_excel(io.BytesIO(r.content))
    d.to_csv(CSV, index=False)
    DATA.write_text(datetime.now(timezone.utc).isoformat(timespec="seconds") + "\n" + URL + "\n")


if __name__ == "__main__":
    scarica()
    print(CSV, len(pd.read_csv(CSV)), DATA.read_text().strip())
