"""Solo conteggio dei casi (nessun prezzo, nessun rendimento): società che bruciano cassa e ne hanno per meno di 1 o 2 anni. Dati: SEC «frames», anni 2016-2023."""
import json
from pathlib import Path

D = Path(__file__).with_name("dati")


def leggi(nome, y):
    return {r["cik"]: r["val"] for r in json.load(open(D / f"{nome}_{y}.json"))["data"]}


for y in (2016, 2018, 2020, 2022, 2023):
    c, o = leggi("cassa", y), leggi("flusso", y)
    k = set(c) & set(o)
    b = [i for i in k if o[i] < 0]
    print(y, "societa", len(k), "bruciano", len(b), "meno di 1 anno", sum(c[i] < -o[i] for i in b), "meno di 2 anni", sum(c[i] < -2 * o[i] for i in b))
