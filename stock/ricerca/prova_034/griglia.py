"""Prova 34: la volatilità implicita come segnale sullo SPY. Elenco esatto delle varianti (scritto prima di ogni calcolo, 13 dicembre 2026). Non legge dati."""
from __future__ import annotations


def griglia() -> list[dict]:
    g: list[dict] = []
    # A. Struttura a termine: S = VIX / VIX3M alla chiusura di t. Lungo SPY quando S < soglia (curva in contango), altrimenti fuori o corto.
    for soglia in (0.90, 0.95, 1.00):
        for lato in ("lungo_o_fuori", "lungo_o_corto"):
            g.append({"famiglia": "A struttura a termine", "nome": f"A termine|soglia={soglia}|{lato}", "soglia": soglia, "lato": lato})
    # B. Premio per la varianza: PV = VIX^2 - (volatilità realizzata dello SPY su R giorni, annualizzata)^2.
    for R in (10, 21):
        for regola in ("positivo", "sopra_mediana_252"):
            for lato in ("lungo_o_fuori", "lungo_o_corto"):
                g.append({"famiglia": "B premio varianza", "nome": f"B premio|R={R}|{regola}|{lato}", "R": R, "regola": regola, "lato": lato})
    # C. Picco di paura: VIX chiude sopra la sua media di 10 giorni di almeno X (e SPY sopra la media di 200): comprato lo SPY, tenuto T giorni.
    for X in (0.10, 0.15):
        for T in (1, 5):
            g.append({"famiglia": "C picco di paura", "nome": f"C picco|X={X}|T={T}", "X": X, "T": T})
    return g


if __name__ == "__main__":
    g = griglia()
    print("varianti:", len(g), "| famiglie:", len({x["famiglia"] for x in g}), "| N per lo sconto:", len(g))
