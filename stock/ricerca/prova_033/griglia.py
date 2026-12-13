"""Prova 33: le coppie di azioni (pairs trading). Elenco esatto delle varianti (scritto prima di ogni calcolo, 13 dicembre 2026). Non legge dati."""
from __future__ import annotations


def griglia() -> list[dict]:
    g: list[dict] = []
    # A. Distanza (Gatev, Goetzmann e Rouwenhorst 2006): formazione F giorni, prime P coppie per somma dei quadrati delle differenze
    #    dei prezzi normalizzati, apertura a K deviazioni standard (della formazione), chiusura all'incrocio, scadenza 126 giorni
    for F in (126, 252):
        for P in (20, 50):
            for K in (1.5, 2.0):
                for filtro in ("tutte", "stesso_settore"):
                    g.append({"famiglia": "A distanza", "nome": f"A distanza|F={F}|P={P}|K={K}|{filtro}",
                              "F": F, "P": P, "K": K, "filtro": filtro})
    # B. Residuo di regressione (Vidyamurthy 2004; Krauss 2017): formazione 252 giorni, coppie con test di Dickey-Fuller del residuo a p < 0,05,
    #    prime P per p più basso, apertura a K deviazioni standard del residuo, chiusura a 0,5 deviazioni verso lo zero
    for P in (20, 50):
        for K in (1.5, 2.0):
            g.append({"famiglia": "B residuo", "nome": f"B residuo|F=252|P={P}|K={K}|tutte", "F": 252, "P": P, "K": K, "filtro": "tutte"})
    return g


if __name__ == "__main__":
    g = griglia()
    print("varianti:", len(g), "| famiglie:", len({x["famiglia"] for x in g}), "| N per lo sconto:", len(g))
