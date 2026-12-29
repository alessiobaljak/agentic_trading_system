"""Prova 214: sub.txt ridotto dai Financial Statement Data Sets della SEC, 2015-2024. Uso: python3 -m stock.ricerca.prova_214.scarica"""
import io, time, zipfile
from pathlib import Path
import pandas as pd, requests

D = Path(__file__).resolve().parents[1] / "dati" / "p214"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
COL = ["adsh", "cik", "sic", "countryba", "stprba", "cityba", "zipba", "form", "filed"]


def main():
    D.mkdir(exist_ok=True)
    for q in [f"{a}q{i}" for a in range(2015, 2025) for i in range(1, 5)]:
        f = D / f"sub_{q}.parquet"
        if f.exists():
            continue
        z = D / "passaggio.zip"
        with requests.get(f"https://www.sec.gov/files/dera/data/financial-statement-data-sets/{q}.zip", headers=UA, stream=True, timeout=300) as r:
            r.raise_for_status()
            with open(z, "wb") as h:
                for b in r.iter_content(1 << 20):
                    h.write(b)
        with zipfile.ZipFile(z) as k:
            d = pd.read_csv(io.BytesIO(k.read("sub.txt")), sep="\t", usecols=COL, dtype=str)
        d[d.form.isin(["10-K", "10-Q"])].to_parquet(f, index=False)
        z.unlink()
        time.sleep(1)
    print("trimestri", len(list(D.glob("sub_*.parquet"))))


if __name__ == "__main__":
    main()
