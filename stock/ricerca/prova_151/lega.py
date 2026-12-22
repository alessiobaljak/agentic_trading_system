"""Prova 151: lega ogni evento (simbolo, giorno) ai CIK candidati (AMBIGUITA.md, punto 7). Nessun rendimento.
Fonte 1: moduli 3/4/5 della SEC (simbolo dichiarato dall'emittente, +/- 270 giorni, anche coi nomi precedenti del simbolo).
Fonte 2: company_tickers.json di oggi. Fonte 3 (solo se 1 e 2 sono vuote): nome della societa' contro l'elenco dei nomi di EDGAR.
Lancio: python3 -W ignore -m stock.ricerca.prova_151.lega
"""
from __future__ import annotations

import json
import re
from collections import Counter

import numpy as np
import pandas as pd

from stock.ricerca.prova_151 import scarica as sc

DATI = sc.DATI
FINESTRA = pd.Timedelta(days=270)
BORSE = {"NYSE", "NASDAQ", "AMEX", "NYSEARCA", "OTC", "OTCBB", "OTCQB", "OTCQX", "NYS", "NAS", "NONE", "N", "A", "THE", "NASD", "ASE"}


def simboli_del_testo(t: str) -> set:
    parti = re.split(r"[^A-Z\.\-]+", str(t).upper())
    return {p.strip(".-").replace("-", ".") for p in parti if p.strip(".-") and p not in BORSE and len(p.strip(".-")) <= 6}


def indice_345() -> dict:
    d = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted((DATI / "form345").glob("*.csv.gz"))])
    d["FILING_DATE"] = pd.to_datetime(d["FILING_DATE"])
    d["ISSUERCIK"] = d["ISSUERCIK"].astype(int)
    cache = {t: simboli_del_testo(t) for t in d["ISSUERTRADINGSYMBOL"].unique()}
    righe = {}
    for t, c, g in zip(d["ISSUERTRADINGSYMBOL"], d["ISSUERCIK"], d["FILING_DATE"]):
        for s in cache[t]:
            righe.setdefault(s, []).append((g, c))
    return {s: (np.array([x[0] for x in v], dtype="datetime64[ns]"), np.array([x[1] for x in v])) for s, v in righe.items()}


def precedenti() -> dict:
    """simbolo nuovo -> [(vecchio, data del cambio)]"""
    out = {}
    for vecchio, nuovo, quando, c1, c2 in sc.societarie()["cambi"]:
        if vecchio and nuovo and vecchio != nuovo:
            out.setdefault(nuovo, []).append((vecchio, pd.Timestamp(quando)))
    return out


def nomi_del_giorno(simbolo, alias, giorno, prec) -> set:
    nomi = {simbolo} | set(alias.split())
    coda = list(nomi)
    while coda:
        for v, q in prec.get(coda.pop(), ()):
            if q > giorno and v not in nomi:
                nomi.add(v)
                coda.append(v)
    return nomi


def da_345(indice, nomi, giorno) -> set:
    conta = Counter()
    lo, hi = np.datetime64(giorno - FINESTRA), np.datetime64(giorno + FINESTRA)
    for s in nomi:
        if s not in indice:
            continue
        g, c = indice[s]
        conta.update(c[(g >= lo) & (g <= hi)].tolist())
    if not conta:
        return set()
    m = max(conta.values())
    return {c for c, n in conta.items() if n >= 0.2 * m}


def mappa_oggi() -> dict:
    t = json.loads((DATI / "company_tickers.json").read_text())
    out = {}
    for v in t.values():
        out.setdefault(v["ticker"].upper().replace("-", "."), int(v["cik_str"]))
    return out


def main():
    x = pd.read_csv(DATI / "eventi_candidati.csv.gz", parse_dates=["data"], dtype={"simbolo": str}, keep_default_na=False)
    x = x[~x["errore_dato"]]
    indice, prec, oggi = indice_345(), precedenti(), mappa_oggi()
    righe = []
    for t in x.itertuples():
        nomi = nomi_del_giorno(t.simbolo, t.alias, t.data, prec)
        a = da_345(indice, nomi, t.data)
        b = {oggi[t.simbolo]} if t.simbolo in oggi else set()
        if t.ent >= 0 and a:            # titolo aggiunto dalla 134: il simbolo di oggi puo' essere di un'altra societa'
            b = set()
        fonte = ("345+oggi" if a and b else "345" if a else "oggi" if b else "")
        for c in a | b:
            righe.append((t.data, t.col, t.simbolo, int(c), fonte))
    r = pd.DataFrame(righe, columns=["data", "col", "simbolo", "cik", "fonte"])
    r.to_csv(DATI / "evento_cik.csv.gz", index=False)
    r[["cik"]].drop_duplicates().to_csv(DATI / "candidati_cik.csv", index=False)
    chiavi = x[["data", "col"]].drop_duplicates()
    senza = x[~x.set_index(["data", "col"]).index.isin(r.set_index(["data", "col"]).index)]
    senza[["col", "simbolo", "ent", "data"]].to_csv(DATI / "senza_candidato.csv", index=False)
    print("eventi", len(chiavi), "senza candidato", len(senza), "CIK distinti", r["cik"].nunique())
    print("senza candidato, simboli piu' frequenti:", senza["simbolo"].value_counts().head(20).to_dict())


if __name__ == "__main__":
    main()
