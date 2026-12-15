"""Prova 64: il campione scelto con la regola sul nome (REGOLE.md, sezione «Il campione»). Nessun prezzo qui."""
from __future__ import annotations
import re
import pandas as pd

BORSE = ("ARCA", "BATS", "NYSE", "NASDAQ", "AMEX")
PAROLE = ["robot", "artificial", "cloud", "cyber", "blockchain", "genom", "clean", "solar", "wind", "lithium", "battery", "electric vehicle",
          "autonomous", "cannabis", "marijuana", "space", "metaverse", "gaming", "esports", "fintech", "disruptive", "innovation", "internet",
          "digital", "hydrogen", "5g", "drone", "3d", "social", "next gen", "future", "thematic", "millennial", "ai ", "big data", "smart",
          "sustainable"]
ESCLUSE = ["2x", "3x", "ultra", "bull", "bear", "short", "inverse", "leveraged", "daily", "volatility", "bitcoin strategy", "futures",
           "income", "buffer", "etn"]
# lettura (VERIFICA.md punto 2): le regole parlano di «fondi»; l'elenco Alpaca non dice cosa e' un fondo. Un titolo e' un fondo se il nome
# contiene ETF, Fund, ETN, Exchange-Traded o Portfolio (non Trust né Shares: ci sono societa' e SPAC) (scritte prima di guardare un prezzo). Senza questo filtro entrerebbero le societa' (Digital Realty, Clean Harbors...).
FONDO = re.compile(r"\bETFs?\b|\bFund\b|\bETN\b|Exchange[- ]Traded|\bPortfolio\b", re.I)


def e_fondo(nome: str) -> bool:
    return bool(FONDO.search(nome))


def passa_nome(nome: str) -> bool:
    n = nome.lower()
    return any(p in n for p in PAROLE) and not any(x in n for x in ESCLUSE)


def scegli(elenco: pd.DataFrame, solo_fondi: bool = True) -> pd.DataFrame:
    d = elenco[elenco["borsa"].isin(BORSE)].copy()
    d = d[d["nome"].map(passa_nome)]
    if solo_fondi:
        d = d[d["nome"].map(e_fondo)]
    return d.sort_values(["simbolo", "stato"]).reset_index(drop=True)
