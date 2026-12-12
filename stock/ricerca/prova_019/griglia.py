"""Prova 19: l'elenco esatto delle varianti (scritto prima di ogni calcolo, 12 dicembre 2026). Non legge dati: genera i nomi e i parametri.
Il numero e l'elenco per famiglia scritti in REGOLE.md vengono da qui (test_griglia.py li controlla). Non si allarga dopo aver visto i risultati."""
from __future__ import annotations

from itertools import product

OPPOSTO = {"contro"}   # le varianti «contro» (rimbalzo, ritorno) hanno anche la copia con ordine limite in entrata


def _v(famiglia: str, sigla: str, **p) -> dict:
    nome = sigla + "|" + "|".join(f"{k}={v}" for k, v in p.items())
    return {"famiglia": famiglia, "nome": nome, "esecuzione": "mercato", **p}


def griglia() -> list[dict]:
    g: list[dict] = []
    # 1. rottura dell'apertura
    for R, filtro, uscita, direz in product((5, 15, 30), ("nessuno", "volume"), ("fine", "stop_estremo", "stop_centro", "stop_estremo_obiettivo2"),
                                            ("tutte", "con_salto")):
        g.append(_v("rottura dell'apertura", "ORB", R=R, filtro=filtro, uscita=uscita, direz=direz, verso="con"))
    # 2. falsa rottura
    for R, F, bersaglio in product((5, 15, 30), (5, 15), ("centro", "altro_estremo", "fine")):
        g.append(_v("falsa rottura", "FALSA", R=R, F=F, bersaglio=bersaglio, verso="contro"))
    # 3. salto d'apertura (singolo e classifica)
    for th, e, u in product((0.25, 0.5, 1.0), (1, 5, 30), ("fine", "60", "riempimento")):
        g.append(_v("salto d'apertura", "SALTO", forma="singolo", soglia=th, entrata=e, uscita=u, verso="contro"))
    for th, e, u in product((0.25, 0.5, 1.0), (1, 5, 30), ("fine", "60")):
        g.append(_v("salto d'apertura", "SALTO", forma="singolo", soglia=th, entrata=e, uscita=u, verso="con"))
    for e, u, vs in product((1, 5, 30), ("60", "fine"), ("contro", "con")):
        g.append(_v("salto d'apertura", "SALTO", forma="classifica", entrata=e, uscita=u, verso=vs))
    # 4. volume dei primi minuti
    for M, rho, vs, u in product((5, 15, 30), (2, 4), ("con", "contro"), ("fine", "60")):
        g.append(_v("volume dei primi minuti", "VOLAPERT", M=M, rho=rho, verso=vs, uscita=u))
    # 5. prezzo medio del giorno (VWAP)
    for th, u in product((0.25, 0.5, 0.75), ("rientro", "30", "fine")):
        g.append(_v("prezzo medio del giorno", "VWAP", forma="singolo", soglia=th, uscita=u, verso="contro"))
    for th, u in product((0.25, 0.5, 0.75), ("incrocio", "30", "fine")):
        g.append(_v("prezzo medio del giorno", "VWAP", forma="singolo", soglia=th, uscita=u, verso="con"))
    for dec in (5, 15, 30):
        g.append(_v("prezzo medio del giorno", "VWAP", forma="fondi_sempre_dentro", decisione=dec, verso="con"))
    # 6. dall'inizio alla fine della seduta
    for s, e, filtro, vs in product(("prima_mezz_ora", "penultima_mezz_ora", "somma"), (360, 375), ("tutti", "grandi"), ("con", "contro")):
        g.append(_v("inizio e fine della seduta", "CODA", segnale=s, entrata=e, filtro=filtro, verso=vs))
    # 7. impulso con volume
    for L, th, h, vs, vol in product((5, 15, 30), (0.25, 0.5), (15, 60), ("con", "contro"), ("si", "no")):
        g.append(_v("impulso con volume", "IMPULSO", L=L, soglia=th, tenuta=h, verso=vs, volume=vol))
    # 8. scarto dall'indice
    for t, vs, u in product((60, 120, 210), ("contro", "con"), ("60", "fine")):
        g.append(_v("scarto dall'indice", "SCARTO", forma="classifica", tempo=t, verso=vs, uscita=u))
    for L, th, h in product((15, 30, 60), (0.25, 0.5), (30, 60)):
        g.append(_v("scarto dall'indice", "SCARTO", forma="singolo", L=L, soglia=th, tenuta=h, verso="contro"))
    # 9. salto di un minuto (notizie implicite)
    for th, caso, h in product((0.1, 0.2, 0.3), ("notizia_con", "notizia_contro", "senza_notizia_con", "senza_notizia_contro"), (15, 60)):
        g.append(_v("salto di un minuto", "MINUTO", soglia=th, caso=caso, tenuta=h, verso="contro" if caso.endswith("contro") else "con"))
    # 10. livelli di ieri
    for liv, vs, u, ini in product(("massimo_minimo", "chiusura"), ("con", "contro"), ("60", "fine"), (5, 30)):
        g.append(_v("livelli di ieri", "LIVELLI", livello=liv, verso=vs, uscita=u, inizio=ini))
    # 11. ricerca automatica con dati nascosti
    for h, modello, q in product((15, 30, 60), ("ridge", "alberi"), (95, 99)):
        g.append(_v("ricerca automatica", "AUTO", tenuta=h, modello=modello, quantile=q, verso="auto"))
    # copia con ordine limite in entrata per tutte le varianti «contro»
    limite = [{**v, "esecuzione": "limite", "nome": v["nome"] + "|LIMITE"} for v in g if v.get("verso") == "contro"]
    return g + limite


if __name__ == "__main__":
    from collections import Counter

    g = griglia()
    c = Counter((v["famiglia"], v["esecuzione"]) for v in g)
    for (f, e), n in sorted(c.items()):
        print(f"{f:30s} {e:8s} {n}")
    print("TOTALE", len(g), "nomi distinti", len({v['nome'] for v in g}), "famiglie", len({v['famiglia'] for v in g}))
