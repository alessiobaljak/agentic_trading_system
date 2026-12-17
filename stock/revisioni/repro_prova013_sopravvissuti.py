"""Revisione del 17 dicembre 2026, prova 13: (1) beta verso lo SPY nel 2025-2026 (giorno e notte), (2) peso dei titoli usciti dalla borsa:
la stessa serie con i soli titoli attivi oggi nell'elenco di Alpaca, confrontata anno per anno (2018-2022 è dove l'elenco ha gli usciti).
Sola lettura del codice della prova; scrive solo stock/revisioni/repro_prova013_sopravvissuti_esito.json."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
sys.path.insert(0, str(RADICE))
from stock.ricerca import chiuso_gruppo1 as cg  # noqa: E402

cg.attiva()
from stock.ricerca import dati_comuni as dc  # noqa: E402
from stock.ricerca.prova_006 import prova as p6  # noqa: E402
from stock.ricerca.prova_013 import prova as p13  # noqa: E402

INI = pd.Timestamp("2025-01-02")


def sh(x):
    x = pd.Series(x).dropna()
    return float(x.mean() / x.std(ddof=1) * math.sqrt(252)) if len(x) > 2 else float("nan")


def main():
    es = {}
    P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
    tassi = p13.tassi_da_costi()["1 C_posizioni"]
    s, _ = p13.serie_notte(tassi, notte, elig, scambi)
    x = s["netto"]
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna()
    spy_n = (spy["Open"] / spy["Close"].shift(1) - 1).dropna()
    c = x[x.index >= INI]
    es["beta_chiuso"] = {"giorno": p6.regressione(c, spy_cc), "notte": p6.regressione(c, spy_n)}
    es["beta_sviluppo"] = {"giorno": p6.regressione(x[x.index < INI], spy_cc), "notte": p6.regressione(x[x.index < INI], spy_n)}
    tit = dc.elenco_titoli().set_index("simbolo")
    attivi = set(tit.index[tit["stato"] == "active"])
    mask = np.array([cc in attivi for cc in elig.columns])
    el2 = elig & mask[None, :]
    s2, _ = p13.serie_notte(tassi, notte, el2, scambi)
    x2 = s2["netto"]
    es["solo_attivi_oggi"] = {int(a): {"tutti": round(sh(g), 3), "solo_attivi": round(sh(x2[x2.index.year == a]), 3),
                                       "annuo_tutti": round(float(g.mean() * 252), 4), "annuo_solo_attivi": round(float(x2[x2.index.year == a].mean() * 252), 4)}
                              for a, g in x.groupby(x.index.year)}
    es["quota_ammessi_inattivi_per_anno"] = {int(a): round(float(1 - (el2[elig.index.year == a].sum().sum() / max(1, elig[elig.index.year == a].sum().sum()))), 4)
                                            for a in sorted(set(elig.index.year))}
    out = RADICE / "stock/revisioni/repro_prova013_sopravvissuti_esito.json"
    out.write_text(json.dumps(es, indent=1, default=str), encoding="utf-8")
    print(json.dumps(es, default=str)[:2500])


if __name__ == "__main__":
    main()
