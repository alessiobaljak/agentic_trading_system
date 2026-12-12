"""Prova 24: acquisti e vendite dei dirigenti (Form 4). Elenco esatto delle varianti (scritto prima di ogni calcolo, 12 dicembre 2026). Non legge dati."""
from __future__ import annotations

from itertools import product

UNIVERSI = ("500", "2000")          # 500 = le piu' scambiate (come la prova 18); 2000 = le prime 2000 (500 + le 1500 della prova 21)
TENUTE = (21, 63)
EVENTI = [("acquisti di gruppo", "GRUPPO"), ("acquisti del capo", "CAPO"), ("acquisti opportunistici", "OPPORTUNISTICO")]
CORTI = ("spy", "vendite")           # lato corto: SPY, oppure le azioni con vendite di gruppo dei dirigenti (se almeno 10)
QUOTE = (0.10, 0.20)
COPERTURE = ("pari", "spy")


def griglia() -> list[dict]:
    g: list[dict] = []
    for (fam, sigla), H, c, u in product(EVENTI, TENUTE, CORTI, UNIVERSI):
        g.append({"famiglia": fam, "nome": f"{sigla}|tenuta={H}|corto={c}|universo={u}", "segnale": sigla, "tenuta": H, "corto": c, "universo": u})
    for H, q, cop, u in product(TENUTE, QUOTE, COPERTURE, UNIVERSI):
        g.append({"famiglia": "acquisti netti in classifica", "nome": f"NETTI|tenuta={H}|quota={q}|copertura={cop}|universo={u}",
                  "segnale": "NETTI", "tenuta": H, "quota": q, "copertura": cop, "universo": u})
    return g


if __name__ == "__main__":
    from collections import Counter

    g = griglia()
    for f, n in sorted(Counter(v["famiglia"] for v in g).items()):
        print(f"{f:32s} {n}")
    print("TOTALE", len(g), "nomi distinti", len({v["nome"] for v in g}), "famiglie", len({v["famiglia"] for v in g}))
