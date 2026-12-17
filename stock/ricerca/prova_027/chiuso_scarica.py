"""Prova 27, periodo chiuso: riscarica da data.sec.gov (3 richieste al secondo, mai www.sec.gov) i moduli di scarica.py (8-K, NT 10-K, NT 10-Q, SC 13D e /A) piu' i moduli
nuovi «SCHEDULE 13D» e «SCHEDULE 13D/A» (come scritto nel paragrafo «Periodo chiuso» di REGOLE.md) fino all'11 dicembre 2026, per i CIK di `dati/chiuso_p22_sec/`.
Usa `prendi` e `riduci` di scarica.py senza modificarle. Per i CIK gia' scaricati (`dati/p27_sec/`, fino al 31 dicembre 2024) si prendono solo i moduli del 2025-2026 e si
uniscono alle righe vecchie (senza doppioni sul numero di deposito); per i CIK nuovi si prende tutta la storia dal 2014.
Lancio: python3 -m stock.ricerca.prova_027.chiuso_scarica   (riprende: salta i file gia' salvati)"""
import gzip
import json
import time

from stock.ricerca import chiuso_misure_a as cm

cm.apri(27)   # il primo uso di questi dati e' la prova 27
from stock.ricerca.prova_027 import scarica as s27  # noqa: E402

VECCHIO = s27.OUT
NUOVO = s27.RADICE / "stock/ricerca/dati/chiuso_p27_sec"
s27.SRC = s27.RADICE / "stock/ricerca/dati/chiuso_p22_sec"
s27.FORME = s27.FORME + ("SCHEDULE 13D", "SCHEDULE 13D/A")
s27.PAUSA = 0.34


def main():
    NUOVO.mkdir(parents=True, exist_ok=True)
    ciks = sorted(int(p.name[4:14]) for p in s27.SRC.glob("sub_*.json.gz"))
    print(len(ciks), "CIK", time.strftime("%H:%M:%S"), flush=True)
    nonrisolti = []
    for n, c in enumerate(ciks):
        fn = NUOVO / f"sub_{c:010d}.json.gz"
        if fn.exists():
            continue
        fv = VECCHIO / f"sub_{c:010d}.json.gz"
        vecchie = json.load(gzip.open(fv, "rt")) if fv.exists() else []
        s27.INIZIO, s27.FINE = ("2025-01-01" if fv.exists() else "2014-01-01"), "2026-12-11"
        try:
            j = s27.prendi(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
            nuove = s27.riduci(j) if j else []
        except RuntimeError as e:
            nonrisolti.append(c)
            print("NON RISOLTO", c, e, flush=True)
            continue
        viste = {r[4] for r in vecchie}
        tutte = vecchie + [r for r in nuove if r[4] not in viste]
        tmp = fn.with_name(fn.name + ".tmp")
        with gzip.open(tmp, "wt") as f:
            json.dump(tutte, f)
        tmp.rename(fn)
        if n % 100 == 0:
            print(n, "/", len(ciks), time.strftime("%H:%M:%S"), flush=True)
    (NUOVO / "non_risolti.json").write_text(json.dumps(nonrisolti))
    print("FINITO, non risolti:", len(nonrisolti), flush=True)


if __name__ == "__main__":
    main()
