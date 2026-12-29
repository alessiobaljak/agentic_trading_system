"""Tutti i simboli di azioni conosciuti in casa, anche delle società uscite dalla borsa. Solo ricerca: `dati_comuni.py` sta anche sulla macchina del demo e non si tocca per questo."""
import re

import pandas as pd

from stock.ricerca.dati_comuni import DATI, elenco_titoli


def simboli_noti() -> list[str]:
    """Tutti i simboli di azioni visti nei dati in casa: l'elenco di Alpaca, a cui mancano molte società uscite dalla borsa (TWTR, SIVB, ATVI), più quelli delle
    barre mensili, delle barre giornaliere già scaricate e del legame con le società della SEC. È un punto di partenza: si tengono solo quelli con barre nei giorni che servono."""
    s = set(elenco_titoli().simbolo)
    s |= {m.group(1) for f in DATI.glob("alpaca_*_1Day_*.csv.gz") if (m := re.match(r"alpaca_(.+?)_1Day_", f.name))}
    if (DATI / "mensili_tutti.csv.gz").exists():
        s |= set(pd.read_csv(DATI / "mensili_tutti.csv.gz", usecols=["simbolo"], keep_default_na=False).simbolo)
    if (DATI / "legame.parquet").exists():
        s |= set(pd.read_parquet(DATI / "legame.parquet", columns=["sim"]).sim.astype(str).str.split("#").str[0])
    return sorted(x for x in s if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?", x))
