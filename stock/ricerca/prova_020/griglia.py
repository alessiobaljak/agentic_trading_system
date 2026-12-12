"""Prova 20: l'elenco esatto delle varianti a eventi (scritto prima di ogni calcolo, 12 dicembre 2026). Non legge dati.
Il numero e l'elenco per famiglia scritti in REGOLE.md vengono da qui. Non si allarga dopo aver visto i risultati."""
from __future__ import annotations

from itertools import product

FINESTRE = [(-5, 0), (-2, 0), (-1, 0), (-1, 1), (0, 1), (0, 5), (1, 5), (-5, 5)]   # (entrata, uscita) in giorni di borsa dall'evento, alla chiusura
STRUMENTI = ["SPY", "QQQ", "IWM", "IWM-SPY"]
CALENDARI = ["scadenza mensile delle opzioni", "scadenza trimestrale (le quattro streghe)", "ultimo giorno del trimestre",
             "vigilia di festa", "riunione della Fed"]


def _v(famiglia: str, sigla: str, **p) -> dict:
    return {"famiglia": famiglia, "nome": sigla + "|" + "|".join(f"{k}={v}" for k, v in p.items()), **p}


def griglia() -> list[dict]:
    g: list[dict] = []
    for rho, sig, vs, H, cop in product((3, 5), (2, 4), ("con", "contro"), (1, 5, 20), ("pura", "spy")):
        g.append(_v("giorno di notizia", "NOTIZIA", rho=rho, sigma=sig, verso=vs, tenuta=H, copertura=cop))
    for th, cond, vs, H, cop in product((0.05, 0.10), ("nessuna", "conferma", "riempie"), ("con", "contro"), (1, 5, 20), ("pura", "spy")):
        g.append(_v("salto grande", "SALTO", soglia=th, condizione=cond, verso=vs, tenuta=H, copertura=cop))
    for a, H, segno, cop in product((-5, -1, 0), (5, 21, 63), ("lungo", "corto"), ("pura", "spy")):
        g.append(_v("frazionamento", "SPLIT", entrata=a, tenuta=H, segno=segno, copertura=cop))
    for tipo, segno, H, cop in product(("ingresso_500", "uscita_500", "ingresso_100", "uscita_100"), ("lungo", "corto"), (5, 21, 63), ("pura", "spy")):
        g.append(_v("entrata e uscita dall'universo", "UNIVERSO", tipo=tipo, segno=segno, tenuta=H, copertura=cop))
    for cal, (a, b), strumento, segno in product(CALENDARI, FINESTRE, STRUMENTI, ("lungo", "corto")):
        g.append(_v(cal, "CAL", calendario=cal, entrata=a, uscita=b, strumento=strumento, segno=segno))
    for cal, (a, b), hor, vs in product(("ultimo giorno del trimestre", "ultimo giorno del mese"), [(-3, 0), (-3, 1), (-1, 1), (0, 5)],
                                        (63, 21), ("con", "contro")):
        g.append(_v("vetrina di fine periodo", "VETRINA", calendario=cal, entrata=a, uscita=b, orizzonte=hor, verso=vs))
    return g


if __name__ == "__main__":
    from collections import Counter

    g = griglia()
    for f, n in sorted(Counter(v["famiglia"] for v in g).items()):
        print(f"{f:45s} {n}")
    print("TOTALE", len(g), "nomi distinti", len({v['nome'] for v in g}), "famiglie", len({v['famiglia'] for v in g}))
