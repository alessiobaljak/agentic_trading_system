"""Prova 148, passo 4: tutti gli N-CEN (fino al 31/12/2024) dei fondi che hanno un primo SC 13D, per borsa e simbolo scritti dal fondo.
Lancio: python3 -B -m stock.ricerca.prova_148.scarica3"""
import pandas as pd

from stock.ricerca.prova_148.sec import prendi
from stock.ricerca.prova_148.scarica2 import DATI, indice


def main():
    d = indice()
    e = pd.read_csv(DATI / "tredici.csv")
    n = d[d.modulo.isin(["N-CEN", "N-CEN/A"]) & d.cik.isin(set(e[e.fondo_chiuso].cik)) & (d.data <= "2024-12-31")]
    mancanti = []
    for k, rel in enumerate(sorted(set(n.file))):
        f = DATI / "ncen" / rel.split("/")[-1]
        if not f.exists():
            cik, acc = rel.split("/")[2], rel.split("/")[-1][:-4].replace("-", "")
            for url in (f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/primary_doc.xml", "https://www.sec.gov/Archives/" + rel) * 2:
                try:
                    r = prendi(url, tentativi=3)
                except RuntimeError:
                    continue
                if r.status_code == 200:
                    f.write_bytes(r.content[:1_500_000])
                    break
            else:
                mancanti.append(rel)
        if k % 200 == 0:
            print(k, "di", n.file.nunique(), flush=True)
    print("mancanti", len(mancanti), mancanti[:10])
    print("FINITO", n.file.nunique())


if __name__ == "__main__":
    main()
