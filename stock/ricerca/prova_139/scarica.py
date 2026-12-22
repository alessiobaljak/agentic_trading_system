"""Prova 139, scarico dell'archivio FNSPID (Hugging Face, solo lettura): si legge il file di passaggio e si tengono solo data, titolo,
simbolo, indirizzo ed editore (i testi degli articoli, 29 GB, non si salvano). Passo 1 = archivio; nessun prezzo qui.
Uso: python3 scarica.py All_external | nasdaq_exteral_data
"""
from __future__ import annotations

import csv
import gzip
import io
import json
import sys
import time
from pathlib import Path

import requests

DATI = Path(__file__).resolve().parent / "dati"
BASE = "https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/"
COLONNE = ["Date", "Article_title", "Stock_symbol", "Url", "Publisher"]


class Flusso(io.RawIOBase):
    """File remoto letto in ordine; se la connessione cade riparte dal byte in cui era."""

    def __init__(self, url):
        self.url, self.pos, self.resp, self.totale = url, 0, None, None

    def readable(self):
        return True

    def _apri(self):
        r = requests.get(self.url, headers={"Range": f"bytes={self.pos}-"}, stream=True, timeout=120)
        r.raise_for_status()
        if self.pos and r.status_code != 206:
            raise RuntimeError("il server non riprende dal byte chiesto")
        if self.totale is None:
            self.totale = self.pos + int(r.headers["Content-Length"])
        self.resp = r

    def readinto(self, b):
        for tentativo in range(30):
            try:
                if self.resp is None:
                    self._apri()
                d = self.resp.raw.read(len(b))
                if not d and self.pos < self.totale:
                    raise IOError("fine prematura")
                b[: len(d)] = d
                self.pos += len(d)
                return len(d)
            except Exception as err:  # noqa: BLE001
                print("ripresa", self.pos, type(err).__name__, flush=True)
                self.resp = None
                time.sleep(min(5 * (tentativo + 1), 60))
        raise RuntimeError("scarico fallito")


def scarica(nome: str) -> None:
    csv.field_size_limit(2**31 - 1)
    DATI.mkdir(exist_ok=True)
    flusso = Flusso(BASE + nome + ".csv")
    testo = io.TextIOWrapper(io.BufferedReader(flusso, 1 << 20), encoding="utf-8", errors="replace", newline="")
    lettore = csv.reader(testo)
    intest = next(lettore)
    posti = [intest.index(c) for c in COLONNE]
    i_art = intest.index("Article")
    n = storte = 0
    tmp = DATI / f"{nome}.tmp.gz"
    with gzip.open(tmp, "wt", encoding="utf-8", newline="", compresslevel=4) as f:
        w = csv.writer(f)
        w.writerow(COLONNE + ["lunghezza_testo"])
        for riga in lettore:
            if len(riga) != len(intest):
                storte += 1
                continue
            w.writerow([riga[i] for i in posti] + [len(riga[i_art])])
            n += 1
            if n % 500000 == 0:
                print(n, round(flusso.pos / 1e9, 2), "GB", flush=True)
    tmp.rename(DATI / f"{nome}.csv.gz")
    esito = {"righe": n, "righe_storte": storte, "byte_letti": flusso.pos, "byte_totali": flusso.totale, "intestazione": intest}
    (DATI / f"{nome}.json").write_text(json.dumps(esito, indent=1))
    print(json.dumps(esito))


if __name__ == "__main__":
    scarica(sys.argv[1])
