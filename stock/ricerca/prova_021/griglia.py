"""Prova 21: l'elenco esatto delle varianti sulle azioni piccole (scritto prima di ogni calcolo, 12 dicembre 2026). Non legge dati.
Il numero e l'elenco per famiglia scritti in REGOLE.md vengono da qui. Non si allarga dopo aver visto i risultati."""
from __future__ import annotations

from itertools import product

TENUTE = (5, 21, 63)          # giorni di borsa, portafogli sovrapposti (come la prova 18)
QUOTE = (0.05, 0.10)          # il 5% o il 10% piu' alto comprato, il 5% o il 10% piu' basso venduto
COPERTURE = ("pari", "spy")   # pari: lato corto = le azioni piu' basse; spy: lato corto = SPY (niente prestito delle azioni piccole)

# (famiglia, sigla, parametri). Fonte e perche' di ognuno in REGOLE.md. Sono segnali della prova 18 con un perche' forte per le azioni
# piccole, piu' due nuovi (illiquidita', dimensione) e uno stagionale.
SEGNALI = [
    ("rimbalzo", "RIMB", {"K": 5}),
    ("rimbalzo", "RIMB", {"K": 10}),
    ("tendenza", "TEND", {"K": 126, "S": 21}),
    ("tendenza", "TEND", {"K": 252, "S": 21}),
    ("notte e giorno", "NOTTE", {"K": 21}),
    ("notte e giorno", "NOTTE", {"K": 252}),
    ("notte e giorno", "NOTTEGIORNO", {"K": 63}),
    ("volatilita' bassa", "VOLBASSA", {"K": 63}),
    ("lotteria", "LOTTERIA", {"K": 21}),
    ("asimmetria", "ASIMM", {"K": 63}),
    ("asimmetria", "ASIMM", {"K": 252}),
    ("volume insolito", "VOLINS", {"K": 1, "num": 1}),
    ("volume insolito", "VOLINS", {"K": 1, "num": 5}),
    ("salto della notte", "SALTO", {"verso": "rimbalzo"}),
    ("salto della notte", "SALTO", {"verso": "continuazione"}),
    ("distanza dal massimo", "DISTMAX", {"K": 252}),
    ("illiquidita' e dimensione", "AMIHUD", {"K": 63}),
    ("illiquidita' e dimensione", "PICCOLE", {"K": 63}),
    ("beta basso", "BETABASSO", {"K": 252}),
    ("stagione", "STAGIONE", {"tipo": "mese"}),
    ("combinazione", "COMBI", {"parti": "RIMB5+TEND252+VOLBASSA63"}),
]


def griglia() -> list[dict]:
    g: list[dict] = []
    for (fam, sigla, p), H, q, cop in product(SEGNALI, TENUTE, QUOTE, COPERTURE):
        nome = sigla + "|" + "|".join(f"{k}={v}" for k, v in p.items()) + f"|tenuta={H}|quota={q}|copertura={cop}"
        g.append({"famiglia": fam, "nome": nome, "segnale": sigla, "tenuta": H, "quota": q, "copertura": cop, **p})
    return g


if __name__ == "__main__":
    from collections import Counter

    g = griglia()
    for f, n in sorted(Counter(v["famiglia"] for v in g).items()):
        print(f"{f:30s} {n}")
    print("SEGNALI", len(SEGNALI), "TOTALE", len(g), "nomi distinti", len({v['nome'] for v in g}), "famiglie", len({v['famiglia'] for v in g}))
