"""Prova 31: l'universo per valore di borsa. Elenco esatto delle 117 varianti (scritto prima di ogni calcolo, 13 dicembre 2026).
Non legge dati: solo i nomi dei segnali della prova 18 e le 6 combinazioni della prova 29."""
from __future__ import annotations

import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RADICE))

TENUTE = (1, 5, 21)
MODELLI = ("ridge", "segni", "alberi")
CAMBI = ("ogni giorno", "banda 10-20")
N_VECCHIE = 111 + 6              # prove 18 e 29 sull'universo per scambi


def griglia() -> list[dict]:
    from stock.ricerca.prova_018.segnali import tutti
    g: list[dict] = []
    for nome, (fam, _f) in tutti().items():
        for H in TENUTE:
            g.append({"famiglia": f"{fam}", "nome": f"{nome}|tenuta={H}", "parte": "A", "tenuta": H})
    for m in MODELLI:
        for c in CAMBI:
            g.append({"famiglia": "13 combinazione", "nome": f"combinazione|{m}|{c}", "parte": "B"})
    return g


if __name__ == "__main__":
    g = griglia()
    print("varianti:", len(g), "(A:", sum(x["parte"] == "A" for x in g), ", B:", sum(x["parte"] == "B" for x in g), ")")
    print("famiglie:", len({x["famiglia"] for x in g}), "| N per lo sconto:", N_VECCHIE + len(g))
