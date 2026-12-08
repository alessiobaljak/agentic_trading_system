"""Il credito libero nei conti a margine (FINRA) e il PIL nominale come era noto allora (Fed di Filadelfia): i dati della idea I94 del banco
di prova (`stock/prove/banco/SCHEDA_I94.md`, `stock/prove/banco_lotto4b.py`). Gratuiti, senza chiave; i file stanno fuori dal repository
(`file_pubblici.py`).

* **FINRA, «Margin Statistics»**: https://www.finra.org/sites/default/files/2021-03/margin-statistics.xlsx, colonne «Year-Month» e
  «Free Credit Balances in Customers' Securities Margin Accounts» (milioni di dollari). Il file ha le righe dal gennaio 1997, ma questa
  colonna è vuota fino al gennaio 2010 (letto il 7 dicembre 2026): i valori cominciano nel febbraio 2010. Si leggono solo i mesi fino al
  novembre 2024 (la scheda); i mesi vuoti si tolgono.
* **Fed di Filadelfia, Real-Time Data Set, NOUTPUT**: https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/real-time-data/
  data-files/xlsx/noutputqvqd.xlsx, una colonna per annata («NOUTPUT65Q4» … «NOUTPUT26Q4»), una riga per trimestre («1947:Q1»). Per ogni
  annata l'ultimo valore della colonna (il trimestre più recente noto in quell'annata). Un'annata vale per le decisioni dal primo giorno
  del trimestre dopo (la scheda: per una decisione nel trimestre Q l'annata del trimestre Q − 1): si tolgono appena lette quelle che
  varrebbero dal 1° gennaio 2025 in poi (dall'annata del quarto trimestre 2024).
"""
from __future__ import annotations

import io
import re
from datetime import date

import pandas as pd

from stock.dati import file_pubblici

URL_FINRA = "https://www.finra.org/sites/default/files/2021-03/margin-statistics.xlsx"
URL_PIL = ("https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/real-time-data/data-files/xlsx/noutputqvqd.xlsx")
COLONNA_MESE = "Year-Month"
COLONNA_CREDITO = "Free Credit Balances in Customers' Securities Margin Accounts"
ULTIMO_MESE = date(2024, 11, 1)        # la scheda: si leggono solo i mesi fino a novembre 2024
CHIUSO_DAL = date(2025, 1, 1)
ANNATA = re.compile(r"NOUTPUT(\d{2})Q([1-4])")
TRIMESTRE = re.compile(r"(\d{4}):Q([1-4])")


def disponibile_dal(anno: int, trimestre: int) -> date:
    """Il primo giorno del trimestre dopo l'annata (anno, trimestre): da lì l'annata vale per le decisioni (la scheda)."""
    return date(anno + 1, 1, 1) if trimestre == 4 else date(anno, 3 * trimestre + 1, 1)


def leggi_finra(contenuto: bytes) -> tuple[pd.Series, int]:
    """Il credito libero nei conti a margine: il primo giorno del mese → milioni di dollari, dal primo mese con il valore a novembre 2024;
    con il numero delle righe dopo novembre 2024 tolte appena lette."""
    d = pd.read_excel(io.BytesIO(contenuto))
    if COLONNA_MESE not in d.columns or COLONNA_CREDITO not in d.columns:
        raise ValueError(f"FINRA: colonne inattese {list(d.columns)}")
    mese = pd.to_datetime(d[COLONNA_MESE].astype(str).str.strip(), format="%Y-%m", errors="coerce")
    x = pd.Series(pd.to_numeric(d[COLONNA_CREDITO], errors="coerce").to_numpy(float), index=pd.Index(mese.dt.date))
    x = x[mese.notna().to_numpy()]
    dopo = x.index.to_numpy() > ULTIMO_MESE
    x = x[~dopo].dropna()
    if x.index.duplicated().any():
        raise ValueError("FINRA: mesi doppi")
    return x.sort_index(), int(dopo.sum())


def leggi_pil(contenuto: bytes) -> tuple[pd.DataFrame, int]:
    """Le annate del PIL nominale: `annata` (per esempio «16Q2»), `anno` e `trimestre` dell'annata, `ultimo` (il trimestre del suo ultimo
    valore, per esempio «2016:Q1») e `valore` (miliardi di dollari, all'anno), con l'indice `disponibile_dal`; senza le annate che
    varrebbero dal 1° gennaio 2025 (contate)."""
    d = pd.read_excel(io.BytesIO(contenuto))
    if "DATE" not in d.columns:
        raise ValueError(f"NOUTPUT: manca la colonna DATE ({list(d.columns)[:5]})")
    righe, tolte = [], 0
    trimestri = d["DATE"].astype(str).str.strip()
    for c in d.columns:
        m = ANNATA.fullmatch(str(c).strip())
        if not m:
            continue
        aa, q = int(m.group(1)), int(m.group(2))
        anno = 1900 + aa if aa >= 60 else 2000 + aa
        dal = disponibile_dal(anno, q)
        if dal >= CHIUSO_DAL:
            tolte += 1
            continue
        v = pd.to_numeric(d[c], errors="coerce")
        ok = v.notna().to_numpy()
        if not ok.any():
            continue
        k = int(ok.nonzero()[0][-1])
        if not TRIMESTRE.fullmatch(trimestri.iloc[k]):
            raise ValueError(f"NOUTPUT: trimestre inatteso {trimestri.iloc[k]!r}")
        righe.append((pd.Timestamp(dal), f"{aa:02d}Q{q}", anno, q, trimestri.iloc[k], float(v.iloc[k])))
    t = pd.DataFrame(righe, columns=["disponibile_dal", "annata", "anno", "trimestre", "ultimo", "valore"]).set_index("disponibile_dal")
    t.index = pd.DatetimeIndex(t.index)
    return t.sort_index(), tolte


def credito() -> tuple[pd.Series, int]:
    try:
        return file_pubblici.scarica_e_leggi(URL_FINRA, "finra", "margin-statistics.xlsx", leggi_finra)
    except (ValueError, KeyError) as e:
        raise SystemExit(f"FINRA: il file dei conti a margine non si legge ({str(e)[:150]}). Il calcolo non va avanti senza: rilanciare il "
                         "lavoro (il file non letto non resta nella cache).") from e


def pil() -> tuple[pd.DataFrame, int]:
    try:
        return file_pubblici.scarica_e_leggi(URL_PIL, "filadelfia", "noutputqvqd.xlsx", leggi_pil)
    except (ValueError, KeyError) as e:
        raise SystemExit(f"Fed di Filadelfia: il file NOUTPUT non si legge ({str(e)[:150]}). Il calcolo non va avanti senza: rilanciare il "
                         "lavoro (il file non letto non resta nella cache).") from e
