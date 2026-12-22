"""Prova 148, passo 2: il testo completo dei primi SC 13D dei candidati fondi chiusi (intestazione con ora di accettazione e soggetto,
copertina con titolo e CUSIP) e l'ultimo N-CEN di ogni candidato (tipo di fondo). Solo documenti depositati fino al 31/12/2024.
Lancio: python3 -B -m stock.ricerca.prova_148.scarica2"""
from pathlib import Path

import pandas as pd

from stock.ricerca.prova_148.sec import prendi

DATI = Path(__file__).resolve().parent / "dati"


def indice() -> pd.DataFrame:
    return pd.read_csv(DATI / "indice.tsv", sep="\t", header=None, names=["modulo", "nome", "cik", "data", "file"], quoting=3)


def candidati():
    d = indice()
    di = lambda ms: set(d[d.modulo.isin(ms)].cik)
    fondi = di(["N-CSR", "N-CSRS"]) & di(["N-2", "N-2/A", "N-2ASR", "N-CEN", "N-CEN/A"])
    t = d[d.modulo.isin(["SC 13D", "SCHEDULE 13D"]) & (d.data >= "2016-01-01") & (d.data <= "2024-12-31") & d.cik.isin(fondi)]
    return d, t


def salva(rel: str, cartella: str) -> None:
    f = DATI / cartella / rel.split("/")[-1]
    if f.exists():
        return
    r = prendi("https://www.sec.gov/Archives/" + rel)
    f.write_bytes(r.content[:1_500_000] if r.status_code == 200 else b"")


def main():
    d, t = candidati()
    for c in ("d13", "ncen"):
        (DATI / c).mkdir(exist_ok=True)
    ncen = d[d.modulo.isin(["N-CEN", "N-CEN/A"]) & d.cik.isin(set(t.cik)) & (d.data <= "2024-12-31")].sort_values("data").groupby("cik").tail(1)
    for k, rel in enumerate(sorted(set(t.file))):
        salva(rel, "d13")
        if k % 100 == 0:
            print("13D", k, flush=True)
    for k, rel in enumerate(sorted(set(ncen.file))):
        salva(rel, "ncen")
        if k % 100 == 0:
            print("ncen", k, flush=True)
    print("FINITO", len(set(t.file)), len(ncen))


if __name__ == "__main__":
    main()
