"""Prova 35: il ritorno alla media con le regole dei libri e dei video (posizione della chiusura nella barra, RSI a 2 giorni).
Elenco esatto delle varianti (scritto prima di ogni calcolo, 13 dicembre 2026). Non legge dati."""
from __future__ import annotations

FONDI = ("SPY", "QQQ", "IWM")


def griglia() -> list[dict]:
    g: list[dict] = []
    # A. IBS = (chiusura - minimo) / (massimo - minimo) della seduta t. Se IBS < soglia: comprato all'apertura di t+1, venduto alla chiusura di t+U.
    for fondo in FONDI:
        for soglia in (0.10, 0.20):
            for U in (1, 2):
                g.append({"famiglia": "A posizione nella barra (fondi)", "nome": f"A IBS|{fondo}|soglia={soglia}|uscita=t+{U}", "fondo": fondo, "soglia": soglia, "U": U})
    # B. RSI a 2 giorni (Wilder, 2 periodi): RSI2(t) < soglia e chiusura sopra la media di 200 giorni: comprato all'apertura di t+1,
    #    venduto alla chiusura del primo giorno in cui la chiusura supera la media di 5 giorni (al massimo 10 giorni)
    for fondo in FONDI:
        for soglia in (5, 10):
            g.append({"famiglia": "B RSI a 2 giorni (fondi)", "nome": f"B RSI2|{fondo}|soglia={soglia}", "fondo": fondo, "soglia": soglia})
    # C. Fra azioni (500 dell'universo del mese): ogni giorno il 10% con IBS più basso, in pari con lo SPY; filtro: sopra la media di 200 giorni o nessuno
    for filtro in ("sopra_media_200", "nessuno"):
        g.append({"famiglia": "C IBS fra azioni", "nome": f"C IBS azioni|10%|{filtro}", "filtro": filtro})
    return g


if __name__ == "__main__":
    g = griglia()
    print("varianti:", len(g), "| famiglie:", len({x["famiglia"] for x in g}), "| N per lo sconto:", len(g))
