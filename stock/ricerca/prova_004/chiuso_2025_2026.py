"""Prova 4 rifatta con i costi misurati (prova 39), periodo chiuso 2025-2026 (17 dicembre 2026): solo p4_misurato_variante3 (variante 3 della
prova 4, costo misurato all'apertura). Codice: prova_039/prove_4_6.py (che a sua volta prende da prova_004/prova.py la funzione esegui con una
riga cambiata), senza modifiche; la tabella dei costi misurati e' quella della prova 30 (2016-2024), non si rimisura.
Uso: python3 -m stock.ricerca.prova_004.chiuso_2025_2026"""
from stock.ricerca import chiuso_gruppo1 as cg

cg.apri(4)
cg.attiva()
from stock.ricerca.prova_039 import prove_4_6 as pp  # noqa: E402

p4, cs = pp.p4, pp.cs
QUI = p4.QUI


def main():
    spy, op, cl, vo, dv, membri = p4.carica()
    R = cs.rango_mensile(cl.index, cl.columns)
    p4.CM = cs.costo_da_rango(R, "apertura")
    x, nota = p4.esegui_c(3, spy, op, cl, vo, dv, membri)
    print("ultimo giorno", x.index[-1].date(), "nota", nota)
    r = cg.scrivi(QUI, "4 (rifatta nella 39)", "p4_misurato_variante3 · rendimento (variante 3, costi misurati)", x, "E",
                  note=f"Note della simulazione intera (2016-2026): {nota}. Costi misurati: tabella della prova 30 sul 2016-2024, invariata.")
    print(r)


if __name__ == "__main__":
    main()
