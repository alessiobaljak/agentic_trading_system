"""Prova 144: gli eventi coperti (copertura_eventi.csv, colonna «unito», così com'è) con le barre del simbolo e i controlli della 70
(validità a-e, frazionamento, prezzo inchiodato). Nessun rendimento di strategia."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd

from stock.ricerca.prova_070 import prova as P70
from stock.ricerca.prova_144 import prezzi

QUI = Path(__file__).resolve().parent
P70.percorso = prezzi.percorso          # stessi file della 70 più quelli nuovi di questa prova


def carica_copertura() -> pd.DataFrame:
    return pd.read_csv(QUI / "copertura_eventi.csv", keep_default_na=False)


def prepara(cal=None) -> list[dict]:
    cal = P70.calendario() if cal is None else cal
    t = carica_copertura()
    ev77 = pd.read_csv(QUI.parent / "prova_077" / "risultati" / "simboli_eventi.csv", keep_default_na=False)
    assert len(t) == len(ev77) and (t["cik"].values == ev77["cik"].values).all() and (t["data_D"].values == ev77["data_D"].values).all()
    soc = {s["cik"]: s for s in P70.leggi_societa()}
    cache, out = {}, []
    for k, e in t.iterrows():
        m = ev77.iloc[k]
        acc = next(x[2] for x in soc[e["cik"]]["moduli"] if x[0] == m["modulo"] and x[1] == m["deposito"])
        D = int(cal.get_indexer([pd.Timestamp(e["data_D"])])[0])
        assert D >= 0, e["data_D"]
        q = {"cik": int(e["cik"]), "nome": e["societa"], "forma": m["modulo"], "D": D, "simbolo": e["unito"], "ftd": e["ftd"],
             "nse": P70.primo_nse(soc[e["cik"]], acc), "sym": None, "scartato": "", "inchiodato": False}
        out.append(q)
        s = e["unito"]
        if not s:
            q["scartato"] = "senza simbolo"
            continue
        if s not in cache:
            cache[s] = P70.carica(s, cal)
        sym = cache[s]
        if sym is None:
            q["scartato"] = "senza prezzi Alpaca"
            continue
        mot = P70.validita(sym, D, q["nse"] or None, cal)
        if not mot and D + 5 >= len(cal):
            mot = "fine dei dati"
        if not mot and P70.frazionato(sym, D):
            mot = "frazionamento o dividendo straordinario fra D-1 e D+5"
        if mot:
            q["scartato"] = mot
            continue
        q["sym"] = sym
        q["inchiodato"] = P70.inchiodato(sym, D)
    return out
