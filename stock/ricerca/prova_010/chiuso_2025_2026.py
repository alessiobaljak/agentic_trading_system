"""Prova 10, periodo chiuso 2025-2026 (17 dicembre 2026): solo serie_yahoo_2 = variante «2 K=3 con filtro SPY agitato», Yahoo, codice di
prova.py senza modifiche (serie_variante). Uso: python3 -m stock.ricerca.prova_010.chiuso_2025_2026"""
from stock.ricerca import chiuso_gruppo1 as cg

cg.apri(10)
cg.attiva()          # prima dell'import: prova.py prende giornalieri_yahoo per nome
from stock.ricerca.prova_010 import prova as p10  # noqa: E402

NOME = "2 K=3 con filtro SPY agitato"


def main():
    px = p10.giornalieri_yahoo(p10.FONDI)
    O, C = p10.prepara(px)
    s, spy, info = p10.serie_variante(O, C, **p10.VARIANTI[NOME])
    print("ultimo giorno", s.index[-1].date(), info)
    r = cg.scrivi(p10.QUI, "10", "serie_yahoo_2 · netto (K=3 con filtro SPY agitato)", s, "E", note=f"Info della simulazione intera (1999-2026): {info}.")
    print(r)


if __name__ == "__main__":
    main()
