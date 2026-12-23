"""CIK dal simbolo di allora: moduli 3/4/5 della SEC (+/- 270 giorni, dati gia' scaricati dalla prova 151), poi company_tickers."""
from __future__ import annotations
import json
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path
import pandas as pd
from stock.ricerca import dati_comuni as dc

P151 = dc.DATI.parent / "prova_151" / "dati"
FINESTRA = pd.Timedelta(days=270)


@lru_cache(maxsize=1)
def indice():
    cache_file = Path(__file__).resolve().parent / "dati" / "indice345.pkl"
    if cache_file.exists():
        return pd.read_pickle(cache_file)
    d = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted((P151 / "form345").glob("*.csv.gz"))])
    d["FILING_DATE"] = pd.to_datetime(d["FILING_DATE"])
    d = d[d["FILING_DATE"] <= "2024-12-31"]
    cache = {t: {p.strip(".-").replace("-", ".").replace("/", ".") for p in re.split(r"[^A-Z\.\-/]+", t.upper())} - {""}
             for t in d["ISSUERTRADINGSYMBOL"].unique()}
    righe = {}
    for t, c, g, n in zip(d["ISSUERTRADINGSYMBOL"], d["ISSUERCIK"], d["FILING_DATE"], d["ISSUERNAME"]):
        for s in cache[t]:
            righe.setdefault(s, []).append((g, int(c), n))
    pd.to_pickle(righe, cache_file)
    return righe


@lru_cache(maxsize=1)
def oggi():
    t = json.loads((dc.DATI / "sec_company_tickers.json").read_text())
    out = {}
    for v in t.values():
        out.setdefault(v["ticker"].upper().replace("-", "."), (int(v["cik_str"]), v["title"]))
    return out


def candidati(simbolo: str, giorno: pd.Timestamp) -> tuple[list[tuple[int, str, int]], str]:
    """[(cik, nome, quanti moduli)] con almeno il 20% del primo; fonte."""
    conta, nomi = Counter(), {}
    for g, c, n in indice().get(simbolo, []):
        if giorno - FINESTRA <= g <= giorno + FINESTRA:
            conta[c] += 1
            nomi[c] = n
    if conta:
        m = max(conta.values())
        return [(c, nomi[c], n) for c, n in conta.most_common() if n >= 0.2 * m], "moduli345"
    if simbolo in oggi():
        c, n = oggi()[simbolo]
        return [(c, n, 0)], "company_tickers"
    return [], "nessuna"
