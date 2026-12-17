"""Prova 13, periodo chiuso 2025-2026 (17 dicembre 2026): solo serie_1 · netto = «1 C_posizioni» (costi d'asta misurati nella parte A sul 2016-2024,
tabella invariata: non si rimisura), W = 252. Codice di prova.py senza modifiche (segnale_e_gruppi, tassi_da_costi, serie_notte).
Uso: python3 -m stock.ricerca.prova_013.chiuso_2025_2026"""
from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca.prova_013 import prova as p13

QUI = p13.QUI


def main():
    cg.apri(13)
    cg.attiva()
    P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
    tassi = p13.tassi_da_costi()["1 C_posizioni"]
    s, saltati = p13.serie_notte(tassi, notte, elig, scambi)
    x = s["netto"]
    print("ultimo giorno", x.index[-1].date(), "saltati", saltati, "tassi", tassi)
    r = cg.scrivi(QUI, "13", "serie_1 · netto (1 C_posizioni, costi d'asta misurati 2016-2024)", x, "E",
                  note=f"Tassi (chiusura, apertura) per gruppo, dalla parte A del 2016-2024: {tassi}. Giorni saltati (meno di 100 titoli): {saltati}.")
    print(r)


if __name__ == "__main__":
    main()
