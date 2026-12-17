"""Prova 6 rifatta con i costi misurati (prova 39), periodo chiuso 2025-2026 (17 dicembre 2026): solo p6_misurato_W252 (colonna mis, W = 252).
Codice: prova_039/prove_4_6.py (serie_variante_c) senza modifiche; tabella dei costi della prova 30 sul 2016-2024, invariata.
Uso: python3 -m stock.ricerca.prova_006.chiuso_2025_2026"""
from stock.ricerca import chiuso_gruppo1 as cg

cg.apri(6)
cg.attiva()
from stock.ricerca.prova_039 import prove_4_6 as pp  # noqa: E402

p6, cs = pp.p6, pp.cs
QUI = p6.QUI


def main():
    P, spy, u = p6.carica()
    cal = P["Close"].index
    notte, elig, scambi = p6.prepara(P, u)
    R = cs.rango_mensile(cal, notte.columns)
    p6.CC, p6.CO = cs.costo_da_rango(R, "chiusura"), cs.costo_da_rango(R, "apertura")
    s, info = p6.serie_variante_c(252, notte, elig, scambi, cal)
    x = s["mis"]
    print("ultimo giorno", x.index[-1].date(), "info", info)
    r = cg.scrivi(QUI, "6 (rifatta nella 39)", "p6_misurato_W252 · mis (W = 252, costi misurati)", x, "E",
                  note=f"Info della simulazione intera (2016-2026): {info}. Costi misurati: tabella della prova 30 sul 2016-2024, invariata.")
    print(r)


if __name__ == "__main__":
    main()
