"""Controllo dell'installazione: con le librerie appena messe calcola davvero i pesi delle cinque strategie (su prezzi finti) e la pagina (sullo stato
del repository, cartella in STATO_PROVA). Nessuna rete, nessuna chiave, nessun ordine, nessun file. Uscita 0 se va."""
from __future__ import annotations

import os
import sys
import warnings
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from stock.demo2 import esegui as E
from stock.demo2.macchina import avvia as V


def dati_finti(g: pd.Timestamp) -> dict:
    giorni = pd.DatetimeIndex(E.giorni_borsa(pd.Timestamp("2015-01-02").date(), g.date()))
    caso = np.random.default_rng(1)
    p = pd.Series(100 * np.cumprod(1 + caso.normal(0.0004, 0.01, len(giorni))), index=giorni)
    tab = pd.DataFrame({k: p for k in ("Open", "High", "Low", "Close", "AdjClose")})
    vix = pd.Series(17 + caso.normal(0, 1, len(giorni)), index=giorni)
    tutti = pd.date_range(giorni[0], g - pd.Timedelta(days=1))
    return {"SPY": tab, "IEF": tab, "VIX9D": vix - 1, "VIX": vix, "EPU": pd.Series(100 + caso.normal(0, 20, len(tutti)), index=tutti),
            "VIX_Y": pd.DataFrame({k: vix for k in ("Open", "High", "Low", "Close", "AdjClose")}), "errori": {}}


def principale() -> int:
    warnings.simplefilter("ignore")
    g = pd.Timestamp("2026-12-23")
    adesso = datetime(2026, 12, 23, 15, 33, tzinfo=E.A.NY)
    pesi, note, _, errori, ferme = E.quote_strategie(dati_finti(g), g, adesso, {"pesi": {}, "decisioni_56": {}})
    assert not errori and not ferme, (errori, ferme)
    assert set(pesi) == set(E.STRATEGIE) and all(x in (0.0, 1.0) for x in pesi.values()), pesi
    d = V.pagina(Path(os.environ["STATO_PROVA"]))
    assert len(d["parti"]) == 5 and d["conto"]["parti"], "la pagina non torna"
    print(f"controllo del codice nuovo: bene (Python {sys.version.split()[0]}, numpy {np.__version__}, pandas {pd.__version__})")
    return 0


if __name__ == "__main__":
    sys.exit(principale())
