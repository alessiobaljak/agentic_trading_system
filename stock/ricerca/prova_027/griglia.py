"""Prova 27: allarmi e richieste nei documenti depositati (8-K voci, avvisi di ritardo NT, 13D). Elenco esatto delle varianti (scritto prima di ogni calcolo, 12 dicembre 2026). Non legge dati."""
from __future__ import annotations

TENUTE = (5, 21, 63)
# (famiglia, sigla, lato, cosa). Lato corto = azione venduta e SPY comprato per lo stesso valore; lato lungo = il contrario.
EVENTI = [
    ("allarme contabile", "VOCE_4_02", "corto", "8-K voce 4.02: i bilanci vecchi non sono piu' affidabili"),
    ("allarme contabile", "VOCE_4_01", "corto", "8-K voce 4.01: cambio del revisore dei conti"),
    ("allarme contabile", "NT_10K", "corto", "avviso di ritardo del bilancio annuale (modulo NT 10-K)"),
    ("allarme contabile", "NT_10Q", "corto", "avviso di ritardo del bilancio trimestrale (modulo NT 10-Q)"),
    ("allarme contabile", "GRUPPO_CONTABILE", "corto", "uno qualunque dei quattro eventi sopra"),
    ("allarme di cassa", "VOCE_3_01", "corto", "8-K voce 3.01: avviso di non conformita' alla quotazione"),
    ("allarme di cassa", "VOCE_2_04", "corto", "8-K voce 2.04: debito che diventa subito dovuto"),
    ("allarme di cassa", "VOCE_2_06", "corto", "8-K voce 2.06: svalutazioni importanti"),
    ("allarme di cassa", "VOCE_3_02", "corto", "8-K voce 3.02: vendita di azioni non registrate (diluizione)"),
    ("allarme di cassa", "GRUPPO_CASSA", "corto", "uno qualunque dei quattro eventi sopra"),
    ("ristrutturazione", "VOCE_2_05", "corto", "8-K voce 2.05: costi di uscita o ristrutturazione"),
    ("investitori attivisti", "SC_13D", "lungo", "nuovo modulo SC 13D (chi supera il 5% con intenzione di influire sull'impresa)"),
]


def griglia() -> list[dict]:
    g: list[dict] = []
    for fam, sigla, lato, _ in EVENTI:
        for H in TENUTE:
            g.append({"famiglia": fam, "nome": f"{sigla}|tenuta={H}|lato={lato}|contro=spy", "segnale": sigla, "tenuta": H, "lato": lato})
    return g


if __name__ == "__main__":
    from collections import Counter

    g = griglia()
    for f, n in sorted(Counter(v["famiglia"] for v in g).items()):
        print(f"{f:32s} {n}")
    print("TOTALE", len(g), "nomi distinti", len({v["nome"] for v in g}), "famiglie", len({v["famiglia"] for v in g}))
