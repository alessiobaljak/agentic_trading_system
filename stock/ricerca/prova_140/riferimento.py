"""Prova 140, passo 1: la 13 rifatta con l'universo vecchio e il codice di oggi, confrontata con le serie registrate.
Scrive solo in prova_140/risultati/. Uso: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_140.riferimento [sviluppo|chiuso]"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca.prova_013 import prova as p13
from stock.ricerca.vault import controlla_serie

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"


def main(periodo):
    registrata = p13.RIS / ("serie_1.csv" if periodo == "sviluppo" else "chiuso_2025_2026_serie.csv")
    if periodo == "chiuso":
        cg.attiva()                       # NON apri(): il periodo e' gia' aperto per la 13
    P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
    s, saltati = p13.serie_notte(p13.tassi_da_costi()["1 C_posizioni"], notte, elig, scambi)
    controlla_serie(s["netto"], prova=13)
    v = pd.read_csv(registrata, index_col=0, parse_dates=True)
    v = v["netto" if periodo == "sviluppo" else "serie"]
    x = s["netto"].reindex(v.index)
    d = (x - v).abs()
    esito = {"periodo": periodo, "giorni_registrati": len(v), "giorni_rifatti": int(x.notna().sum()), "scarto_massimo": float(d.max()),
             "giorni_oltre_1e-9": int((d > 1e-9).sum()), "saltati": saltati, "sharpe_registrato": p13.sharpe(v), "sharpe_rifatto": p13.sharpe(x)}
    pd.DataFrame(s).to_csv(RIS / f"riferimento_{periodo}.csv", index_label="giorno")
    (RIS / f"riferimento_{periodo}.json").write_text(json.dumps(esito, indent=1))
    print(json.dumps(esito))


if __name__ == "__main__":
    main(sys.argv[1])
