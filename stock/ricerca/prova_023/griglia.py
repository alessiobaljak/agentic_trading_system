"""Prova 23: i riacquisti con i dati puliti. Elenco esatto delle varianti (scritto prima di ogni calcolo, 12 dicembre 2026). Non legge dati."""
from __future__ import annotations

# (nome, famiglia, parametri). Una regola principale e due controlli. Non si allarga dopo aver visto i risultati.
VARIANTI = [
    ("RIACQUISTI_PULITI|tenuta=63|quota=0.1|copertura=pari", "riacquisti", {"ruolo": "principale", "tenuta": 63, "quota": 0.10, "copertura": "pari"}),
    ("RIACQUISTI_PULITI|tenuta=21|quota=0.1|copertura=pari", "riacquisti", {"ruolo": "controllo", "tenuta": 21, "quota": 0.10, "copertura": "pari"}),
    ("RIACQUISTI_PULITI|tenuta=63|quota=0.1|copertura=spy", "riacquisti", {"ruolo": "controllo", "tenuta": 63, "quota": 0.10, "copertura": "spy"}),
]


def griglia() -> list[dict]:
    return [{"nome": n, "famiglia": f, **p} for n, f, p in VARIANTI]


if __name__ == "__main__":
    g = griglia()
    print("TOTALE", len(g), "nomi distinti", len({v["nome"] for v in g}), "famiglie", len({v["famiglia"] for v in g}))
