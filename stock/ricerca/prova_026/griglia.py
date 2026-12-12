"""Prova 26: il momento del comunicato degli utili (ritardo, venerdi', dopo le 16). Elenco esatto delle varianti (scritto prima di ogni calcolo, 12 dicembre 2026). Non legge dati."""
from __future__ import annotations

from itertools import product

QUOTE = (0.10, 0.20)
COPERTURE = ("pari", "spy")
TENUTE_CLASSIFICA = (21, 63)
TENUTE_EVENTI = (5, 21, 63)
CLASSIFICHE = [("ritardo in classifica", "RITARDO_ANNO", "giorni di ritardo sul comunicato dello stesso trimestre dell'anno prima (piu' ritardo = venduto)"),
               ("ritardo in classifica", "RITARDO_MEDIA", "giorni di ritardo sulla media dei 3 stessi trimestri precedenti (piu' ritardo = venduto)")]
# (famiglia, sigla, lato, cosa)
EVENTI = [("ritardo a eventi", "IN_RITARDO", "corto", "comunicato con almeno 7 giorni di ritardo sull'anno prima"),
          ("ritardo a eventi", "IN_ANTICIPO", "lungo", "comunicato con almeno 7 giorni di anticipo sull'anno prima"),
          ("venerdi' e sera", "VENERDI", "corto", "comunicato di venerdi' (qualsiasi ora)"),
          ("venerdi' e sera", "VENERDI_SERA", "corto", "comunicato di venerdi' dopo le 16:00 di New York")]


def griglia() -> list[dict]:
    g: list[dict] = []
    for (fam, sigla, _), H, q, cop in product(CLASSIFICHE, TENUTE_CLASSIFICA, QUOTE, COPERTURE):
        g.append({"famiglia": fam, "nome": f"{sigla}|tenuta={H}|quota={q}|copertura={cop}", "segnale": sigla, "tenuta": H, "quota": q, "copertura": cop})
    for (fam, sigla, lato, _), H in product(EVENTI, TENUTE_EVENTI):
        g.append({"famiglia": fam, "nome": f"{sigla}|tenuta={H}|lato={lato}|contro=spy", "segnale": sigla, "tenuta": H, "lato": lato})
    for H in TENUTE_EVENTI:   # i due lati insieme: lunghi gli anticipi, corti i ritardi
        g.append({"famiglia": "ritardo a eventi", "nome": f"ANTICIPO_E_RITARDO|tenuta={H}|lato=due|contro=altro_lato", "segnale": "ANTICIPO_E_RITARDO", "tenuta": H, "lato": "due"})
    return g


if __name__ == "__main__":
    from collections import Counter

    g = griglia()
    for f, n in sorted(Counter(v["famiglia"] for v in g).items()):
        print(f"{f:32s} {n}")
    print("TOTALE", len(g), "nomi distinti", len({v["nome"] for v in g}), "famiglie", len({v["famiglia"] for v in g}))
