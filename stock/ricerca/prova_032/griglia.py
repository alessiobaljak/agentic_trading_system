"""Prova 32: le operazioni dei membri del Congresso. Elenco esatto delle varianti (scritto prima di ogni calcolo, 13 dicembre 2026). Non legge dati."""
from __future__ import annotations

TENUTE = (21, 63)


def griglia() -> list[dict]:
    g: list[dict] = []

    def aggiungi(fam: str, filtro: str, H: int, lato: str = "pari") -> None:
        g.append({"famiglia": fam, "nome": f"{fam}|{filtro}|tenuta={H}|{lato}", "filtro": filtro, "tenuta": H, "lato": lato})

    # A. Acquisti dei membri (titoli, codice [ST]); lato pari = comprato il titolo, venduto lo SPY
    for filtro in ("tutti", "importo_da_15001", "importo_da_50001", "solo_membro"):
        for H in TENUTE:
            aggiungi("A acquisti", filtro, H)
    # B. Gruppo: almeno 2 membri diversi comprano lo stesso titolo entro 30 giorni di borsa dalle pubblicazioni (entra alla seconda pubblicazione)
    for H in TENUTE:
        aggiungi("B gruppo", "due_membri_30g", H)
    # C. Vendite dei membri: venduto il titolo, comprato lo SPY
    for filtro in ("tutte", "importo_da_50001"):
        for H in TENUTE:
            aggiungi("C vendite", filtro, H, "pari_inverso")
    # D. Acquisti di membri di una commissione legata al settore del titolo (condizionata al dato storico delle commissioni)
    for H in TENUTE:
        aggiungi("D commissioni", "commissione_del_settore", H)
    # E. Acquisti di membri con buon passato (rendimento in eccesso sullo SPY a 63 giorni, sui soli acquisti già pubblicati
    #    negli ultimi 24 mesi, almeno 10 acquisti, media > 0)
    for H in TENUTE:
        aggiungi("E buon passato", "membro_passato_positivo", H)
    return g


if __name__ == "__main__":
    g = griglia()
    print("varianti:", len(g), "| famiglie:", len({x["famiglia"] for x in g}), "| N per lo sconto:", len(g))
