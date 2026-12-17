"""Prova 5, periodo chiuso 2025-2026 (17 dicembre 2026): solo rendimenti_variante_3 = variante 3 («settimana, solo date ripetute»), codice di
prova.py senza modifiche (prepara, giorni_reazione, costruisci, simula). Uso: python3 -m stock.ricerca.prova_005.chiuso_2025_2026"""
from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca.prova_005 import prova as p5

QUI = p5.QUI


def main():
    cg.apri(5)
    cg.attiva()
    P, dv, spy, cal, u, ctl = p5.prepara()
    R = p5.giorni_reazione(P, cal, u)
    W, RATE, stw = p5.costruisci("3", R, P, dv, cal, u)
    x, lordo, costi, st = p5.simula(W, RATE, P, spy, cal)
    st.update(stw)
    print("ultimo giorno", cal[-1].date(), "giorni di reazione", len(R), "stat", st)
    r = cg.scrivi(QUI, "5", "rendimenti_variante_3 · netto (settimana, solo date ripetute)", x, "E",
                  note=f"Statistiche della simulazione intera (2016-2026): {st}.\nControlli dati: {ctl}")
    print(r)


if __name__ == "__main__":
    main()
