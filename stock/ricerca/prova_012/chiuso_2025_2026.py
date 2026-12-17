"""Prova 12, periodo chiuso 2025-2026 (17 dicembre 2026): solo serie_2 · meta = variante 2 («notte, prime 100 per scambi»), meta' dei costi
(la lettura del verdetto), codice di prova.py senza modifiche (prepara12, variante2). Uso: python3 -m stock.ricerca.prova_012.chiuso_2025_2026"""
from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca.prova_012 import prova as p12

p6 = p12.p6
QUI = p12.QUI


def main():
    cg.apri(12)
    cg.attiva()
    P, spy, u = p6.carica()
    notte, elig, scambi, segnale, ins, top100, base = p12.prepara12(P, u)
    s, info = p12.variante2(P, notte, segnale, elig, ins, top100, base)
    x = s["meta"]
    print("ultimo giorno", x.index[-1].date(), "info", info)
    r = cg.scrivi(QUI, "12", "serie_2 · meta (variante 2, meta' dei costi)", x, "E", note=f"Info della simulazione intera (2016-2026): {info}.")
    print(r)


if __name__ == "__main__":
    main()
