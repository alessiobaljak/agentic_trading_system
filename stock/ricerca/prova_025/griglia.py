"""Prova 25: i cambiamenti nel testo dei bilanci annuali (10-K). Elenco esatto delle varianti (scritto prima di ogni calcolo, 12 dicembre 2026). Non legge dati."""
from __future__ import annotations

from itertools import product

# (famiglia, sigla, cosa misura). La validita' del segnale in giorni di borsa e' anche la tenuta.
SEGNALI = [
    ("testo intero", "COSENO_TUTTO", "somiglianza del coseno (peso tf-idf) fra il 10-K nuovo e quello dell'anno prima, testo intero"),
    ("testo intero", "JACCARD_TUTTO", "somiglianza di Jaccard fra gli insiemi di parole dei due 10-K, testo intero"),
    ("fattori di rischio", "COSENO_RISCHI", "somiglianza del coseno, solo la voce 1A (fattori di rischio)"),
    ("discussione della direzione", "COSENO_MDA", "somiglianza del coseno, solo la voce 7 (discussione della direzione)"),
    ("tono negativo", "TONO_NEG", "meno la variazione della quota di parole negative (lista Loughran e McDonald) rispetto all'anno prima"),
]
VALIDITA = (63, 126)
QUOTE = (0.10, 0.20)
COPERTURE = ("pari", "spy")


def griglia() -> list[dict]:
    g: list[dict] = []
    for (fam, sigla, _), H, q, cop in product(SEGNALI, VALIDITA, QUOTE, COPERTURE):
        g.append({"famiglia": fam, "nome": f"{sigla}|tenuta={H}|quota={q}|copertura={cop}", "segnale": sigla, "tenuta": H, "quota": q, "copertura": cop})
    return g


if __name__ == "__main__":
    from collections import Counter

    g = griglia()
    for f, n in sorted(Counter(v["famiglia"] for v in g).items()):
        print(f"{f:32s} {n}")
    print("TOTALE", len(g), "nomi distinti", len({v["nome"] for v in g}), "famiglie", len({v["famiglia"] for v in g}))
