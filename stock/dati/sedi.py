"""La città e il settore di ogni azienda per la idea I153 del banco di prova (`stock/prove/banco/SCHEDA_I153.md`): il caricatore piccolo.

* **La sede:** il codice postale dell'indirizzo «business» dell'elenco della SEC (`fatti_sec.sede`: la sede di oggi, come lo studio).
* **Codice postale → contea:** il file del Census Bureau delle aree dei codici postali del censimento del 2010 per contea
  (`zcta_county_rel_10.txt`); un codice su più contee va alla contea con più abitanti del codice (`POPPT`; a pari, il codice di contea più
  piccolo). Un codice postale che non è un'area del censimento (caselle postali, codici di una sola azienda) resta senza città.
* **Contea → area metropolitana:** il file del Census Bureau delle stime di popolazione per area (`cbsa-est2019-alldata.csv`, le aree
  delineate nel 2018): le righe delle contee danno l'area; le **20 aree metropolitane più popolose al censimento del 2010** sono le prime
  20 righe «Metropolitan Statistical Area» per `CENSUS2010POP`.
* **Il settore:** il codice SIC dell'elenco della SEC portato ai 12 settori di Fama e French (`Siccodes12.txt` della biblioteca di
  Kenneth French); un codice fuori da tutti gli intervalli va nel 12, «Other», come dice il file.

File pubblici e gratuiti, scaricati una volta nella cartella dei dati fuori dal repository (`archivio.cartella_dati()/sedi`).
"""
from __future__ import annotations

import io
import time
import zipfile
from pathlib import Path

import pandas as pd
import requests

from stock.dati.archivio import cartella_dati

URL_CODICI = "https://www2.census.gov/geo/docs/maps-data/data/rel/zcta_county_rel_10.txt"
URL_AREE = "https://www2.census.gov/programs-surveys/popest/datasets/2010-2019/metro/totals/cbsa-est2019-alldata.csv"
URL_SETTORI = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Siccodes12.zip"
UA = {"User-Agent": "stock-research (dati pubblici)"}
AREE_PRIME = 20
ALTRO = 12                                     # «Other» dei 12 settori di French: i codici fuori da tutti gli intervalli


def cartella() -> Path:
    p = cartella_dati() / "sedi"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _scarica(url: str, nome: str) -> bytes:
    p = cartella() / nome
    if p.exists():
        return p.read_bytes()
    for n in range(4):
        try:
            r = requests.get(url, headers=UA, timeout=120)
            if r.status_code == 200:
                p.write_bytes(r.content)
                return r.content
        except requests.RequestException:
            pass
        time.sleep(2 ** (n + 1))
    raise SystemExit(f"sedi: {url} non risponde dopo 4 prove. Rilanciare il lavoro.")


def contee(testo: str) -> dict[str, str]:
    """Codice postale (area del censimento 2010) → la contea (5 cifre) con più abitanti del codice; a pari, il codice di contea più
    piccolo. I due codici si portano a 5 cifre con gli zeri davanti (come la contea delle aree, `aree`): un file senza lo zero
    («6037» per Los Angeles) non lascia senza città gli Stati con il codice sotto 10, fra cui la California."""
    d = pd.read_csv(io.StringIO(testo), dtype={"ZCTA5": str, "GEOID": str}, usecols=["ZCTA5", "GEOID", "POPPT"])
    d = d.assign(ZCTA5=d["ZCTA5"].str.strip().str.zfill(5), GEOID=d["GEOID"].str.strip().str.zfill(5))
    d = d.sort_values(["ZCTA5", "POPPT", "GEOID"], ascending=[True, False, True], kind="stable")
    return dict(d.drop_duplicates("ZCTA5")[["ZCTA5", "GEOID"]].itertuples(index=False, name=None))


def aree(testo: str, prime: int = AREE_PRIME) -> tuple[dict[str, str], list[str]]:
    """(contea → area, le `prime` aree metropolitane per abitanti al censimento del 2010)."""
    d = pd.read_csv(io.StringIO(testo), dtype=str, usecols=["CBSA", "STCOU", "LSAD", "CENSUS2010POP"])
    c = d[d["LSAD"] == "County or equivalent"].dropna(subset=["STCOU"])
    contea = dict(zip(c["STCOU"].str.strip().str.zfill(5), c["CBSA"]))
    m = d[d["LSAD"] == "Metropolitan Statistical Area"].copy()
    m["p"] = pd.to_numeric(m["CENSUS2010POP"], errors="coerce")
    grandi = m.sort_values(["p", "CBSA"], ascending=[False, True], kind="stable")["CBSA"].head(prime).tolist()
    return contea, grandi


def intervalli_12(testo: str) -> list[tuple[int, int, int]]:
    """Gli intervalli dei codici SIC dei 12 settori di French: (dal, al, settore)."""
    out, settore = [], None
    for riga in testo.splitlines():
        s = riga.strip()
        if not s:
            continue
        parti = s.split()
        if parti[0].isdigit():                      # « 1 NoDur  Consumer Nondurables ...»: comincia un settore
            settore = int(parti[0])
        elif settore is not None and "-" in parti[0]:
            a, b = parti[0].split("-")
            out.append((int(a), int(b), settore))
    return out


def settore_12(sic: int | None, intervalli: list[tuple[int, int, int]]) -> int | None:
    """Il settore (da 1 a 12) di un codice SIC; fuori da tutti gli intervalli, 12 («Other»); senza codice, None."""
    if sic is None:
        return None
    for a, b, k in intervalli:
        if a <= sic <= b:
            return k
    return ALTRO


def tabelle() -> tuple[dict[str, str], dict[str, str], list[str], list[tuple[int, int, int]]]:
    """(codice postale → contea, contea → area, le 20 aree, gli intervalli dei 12 settori), dalla cartella dei dati o dalla rete."""
    codici = contee(_scarica(URL_CODICI, "zcta_county_rel_10.txt").decode("latin-1"))
    contea, grandi = aree(_scarica(URL_AREE, "cbsa-est2019-alldata.csv").decode("latin-1"))
    z = zipfile.ZipFile(io.BytesIO(_scarica(URL_SETTORI, "Siccodes12.zip")))
    testo = z.read([n for n in z.namelist() if n.lower().endswith(".txt")][0]).decode("latin-1")
    return codici, contea, grandi, intervalli_12(testo)


def area_di(codice_postale: str | None, codici: dict[str, str], contea: dict[str, str], grandi: list[str]) -> str | None:
    """L'area metropolitana (fra le 20 più popolose) di un codice postale; None altrimenti."""
    if not codice_postale:
        return None
    a = contea.get(codici.get(codice_postale[:5].zfill(5), ""))
    return a if a in grandi else None
