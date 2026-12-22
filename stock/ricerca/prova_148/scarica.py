"""Prova 148, passo 1: indici trimestrali di EDGAR (form.gz) 1996-2024, filtrati sui moduli che servono. Nessun indice dal 2025.
Lancio dalla radice: python3 -B -m stock.ricerca.prova_148.scarica"""
import gzip
import re
from pathlib import Path

from stock.ricerca.prova_148.sec import prendi

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
MODULI = {"SC 13D", "SCHEDULE 13D", "N-2", "N-2/A", "N-2ASR", "N-CSR", "N-CSRS", "N-CEN", "N-CEN/A"}
RIGA = re.compile(r"^(.+?)\s{2,}(.+?)\s{2,}(\d+)\s+(\d{4}-\d{2}-\d{2})\s+(edgar/\S+)")


def main():
    (DATI / "indici").mkdir(parents=True, exist_ok=True)
    righe = []
    for a in range(1996, 2025):
        for q in range(1, 5):
            f = DATI / "indici" / f"{a}q{q}.tsv"
            if not f.exists():
                r = prendi(f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/form.gz")
                assert r.status_code == 200, (a, q)
                testo = gzip.decompress(r.content).decode("latin1")
                out = []
                for l in testo.splitlines():
                    m = RIGA.match(l)
                    if m and m.group(1).strip() in MODULI:
                        out.append("\t".join(x.strip() for x in m.groups()))
                f.write_text("\n".join(out))
            righe += [x for x in f.read_text().split("\n") if x]
        print(a, "fatto", flush=True)
    (DATI / "indice.tsv").write_text("\n".join(righe))
    print("righe", len(righe))


if __name__ == "__main__":
    main()
