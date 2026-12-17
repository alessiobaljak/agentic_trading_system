"""Prova 3, periodo chiuso 2025-2026 (17 dicembre 2026): solo la variante 3 (S = 8%, H = 20), codice di prova.py senza modifiche.
Uso: python3 -m stock.ricerca.prova_003.chiuso_2025_2026"""
from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca.prova_003 import prova as p3

QUI = p3.QUI


def main():
    cg.apri(3)
    cg.attiva()
    P, dv, spy, cal, u, ctl = p3.prepara()
    e = p3.eventi(P, dv, spy, cal, u)
    x, lordo, costi, st, reg = p3.simula(e, P, spy, cal, 0.08, 20)
    print("ultimo giorno dati", cal[-1].date(), "eventi accettati", len(e), "stat", st)
    r = cg.scrivi(QUI, "3", "rendimenti_variante_3 · netto (S 8%, H 20)", x, "E",
                  note=f"Statistiche della simulazione intera (2016-2026): {st}.\nControlli dati: {ctl}")
    print(r)


if __name__ == "__main__":
    main()
