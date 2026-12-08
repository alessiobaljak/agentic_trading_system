"""Il rendimento mensile del mercato oltre i contanti della biblioteca di Kenneth French («Mkt-RF» del file F-F_Research_Data_Factors):
serve alla idea I120 del banco di prova (`stock/prove/banco/SCHEDA_I120.md`, `stock/prove/banco_lotto4b.py`), che ne usa la media da
luglio 1926 a dicembre 2014.

Fonte: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip, gratuita, senza chiave. Il file
CSV dentro lo zip ha prima la tabella mensile (righe «AAAAMM, Mkt-RF, SMB, HML, RF», in punti percentuali) e poi quella annuale («Annual
Factors»): si legge solo la mensile, e solo i mesi fino a `fino` (la scheda: dicembre 2014). Il file è quello di oggi (la prima riga dice
con quale base dati CRSP è fatto): i mesi vecchi possono differire di poco da quelli pubblicati allora. Il file sta fuori dal
repository (`file_pubblici.py`).
"""
from __future__ import annotations

import io
import re
import zipfile
from datetime import date

import pandas as pd

from stock.dati import file_pubblici

URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip"
RIGA = re.compile(r"\s*(\d{6})\s*,(.*)")


def leggi(contenuto: bytes, fino: date) -> tuple[pd.Series, str]:
    """«Mkt-RF» mensile in punti percentuali: il primo giorno del mese → valore, dal primo mese a `fino` compreso (il mese di `fino`); con
    la prima riga del file (la base dati da cui è fatto)."""
    z = zipfile.ZipFile(io.BytesIO(contenuto))
    nomi = [n for n in z.namelist() if n.lower().endswith(".csv")]
    if len(nomi) != 1:
        raise ValueError(f"French: lo zip ha {z.namelist()}")
    righe = z.read(nomi[0]).decode("latin-1").splitlines()
    intestazione = next((i for i, r in enumerate(righe) if "Mkt-RF" in r), None)
    if intestazione is None:
        raise ValueError("French: manca l'intestazione con Mkt-RF")
    nomi_col = [c.strip() for c in righe[intestazione].split(",")]
    k = nomi_col.index("Mkt-RF")
    valori = {}
    for r in righe[intestazione + 1:]:
        m = RIGA.fullmatch(r)
        if not m:
            if valori:
                break                            # finita la tabella mensile (riga vuota o «Annual Factors»)
            continue
        aaaamm, resto = m.group(1), m.group(2).split(",")
        mese = date(int(aaaamm[:4]), int(aaaamm[4:]), 1)
        if mese > fino:
            continue
        valori[mese] = float(resto[k - 1])
    if not valori:
        raise ValueError("French: nessun mese letto")
    return pd.Series(valori, dtype=float).sort_index(), righe[0].strip()


def mercato(fino: date) -> tuple[pd.Series, str]:
    try:
        return file_pubblici.scarica_e_leggi(URL, "french", "F-F_Research_Data_Factors_CSV.zip", lambda b: leggi(b, fino))
    except (ValueError, KeyError, zipfile.BadZipFile) as e:
        raise SystemExit(f"French: il file dei fattori non si legge ({str(e)[:150]}). Il calcolo non va avanti senza: rilanciare il lavoro "
                         "(il file non letto non resta nella cache).") from e
