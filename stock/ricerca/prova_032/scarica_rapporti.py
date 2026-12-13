"""Prova 32: scarica i rapporti P (Periodic Transaction Report) della Camera, dal sito dell'ufficio del Clerk (pubblico, senza registrazione).
Regole: REGOLE.md. Al massimo 2 richieste al secondo (pausa di 0,55 s), User-Agent generico, un file zip compresso per anno in
stock/ricerca/dati/p32_rapporti_<anno>.zip, in sola aggiunta, con ripresa (si salta quello che c'e' gia'). Solo rapporti depositati
fino al 31 dicembre 2024 (periodo di sviluppo). Lancio: python3 -m stock.ricerca.prova_032.scarica_rapporti [--indici]"""
from __future__ import annotations

import csv
import io
import sys
import time
import urllib.error
import urllib.request
import zipfile
from datetime import date, datetime, timezone
from pathlib import Path

DATI = Path(__file__).resolve().parents[1] / "dati"
UA = "Mozilla/5.0 (compatible; ricerca-accademica)"
URL_INDICE = "https://disclosures-clerk.house.gov/public_disc/financial-pdfs/%d%s.zip"
URL_PTR = "https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/%d/%s.pdf"
PAUSA = 0.55
FINE = date(2024, 12, 31)
ANNI_INDICE = range(2014, 2025)


def _data(s: str):
    try:
        return datetime.strptime(s.strip(), "%m/%d/%Y").date()
    except ValueError:
        return None


def indice(anno: int) -> list[dict]:
    """Righe P dell'indice annuale (salvato in dati/p32_indice_<anno>.zip), con la data di deposito come date."""
    f = DATI / f"p32_indice_{anno}.zip"
    with zipfile.ZipFile(f) as z:
        t = z.read(f"{anno}FD.txt").decode("utf-8", "replace")
    out = []
    for r in csv.DictReader(io.StringIO(t), delimiter="\t"):
        if r["FilingType"] != "P":
            continue
        d = _data(r["FilingDate"])
        out.append({"doc_id": r["DocID"].strip(), "anno": int(r["Year"]), "depositato": d, "cognome": r["Last"].strip(), "nome": r["First"].strip(),
                    "distretto": r["StateDst"].strip()})
    return out


def tutti_gli_indici() -> list[dict]:
    righe = []
    for a in ANNI_INDICE:
        righe += indice(a)
    return [r for r in righe if r["depositato"] and r["depositato"] <= FINE]


def _scarica(url: str) -> tuple[int, bytes]:
    for tentativo in range(4):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 403, 410):
                return e.code, b""
            time.sleep(5 * (tentativo + 1))
        except (urllib.error.URLError, TimeoutError, OSError):
            time.sleep(5 * (tentativo + 1))
        time.sleep(PAUSA)
    return 0, b""


def scarica_indici() -> None:
    DATI.mkdir(exist_ok=True)
    for a in ANNI_INDICE:
        f = DATI / f"p32_indice_{a}.zip"
        if f.exists():
            continue
        s, b = _scarica(URL_INDICE % (a, "FD"))
        if s == 200:
            f.write_bytes(b)
        time.sleep(PAUSA)


def scarica_rapporti() -> None:
    righe = tutti_gli_indici()
    log = DATI / "p32_scarico_log.csv"
    nuovo = not log.exists()
    with log.open("a", newline="", encoding="utf-8") as lf:
        w = csv.writer(lf)
        if nuovo:
            w.writerow(["ora_utc", "anno", "doc_id", "stato", "byte"])
        fatti = 0
        per_anno: dict[int, list] = {}
        for r in righe:
            per_anno.setdefault(r["anno"], []).append(r)
        for anno, rr in sorted(per_anno.items()):
            fz = DATI / f"p32_rapporti_{anno}.zip"
            with zipfile.ZipFile(fz, "a", zipfile.ZIP_DEFLATED) as z:
                presenti = set(z.namelist())
                for r in rr:
                    nome = f"{r['doc_id']}.pdf"
                    if nome in presenti:
                        continue
                    time.sleep(PAUSA)
                    s, b = _scarica(URL_PTR % (anno, r["doc_id"]))
                    stato = s
                    if s == 200 and b.startswith(b"%PDF"):
                        z.writestr(nome, b)
                    elif s == 200:
                        stato = "non_pdf"
                    w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), anno, r["doc_id"], stato, len(b)])
                    lf.flush()
                    fatti += 1
                    if fatti % 200 == 0:
                        print(f"scaricati {fatti} (anno {anno})", flush=True)


if __name__ == "__main__":
    if "--indici" in sys.argv:
        scarica_indici()
    else:
        scarica_rapporti()
        print("fine", flush=True)
