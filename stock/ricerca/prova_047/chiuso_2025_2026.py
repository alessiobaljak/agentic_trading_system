"""Prova 47, periodo chiuso (17 dicembre 2026). Versione fissata: M3|V-B (pesi.csv deciso sul 1995-2015, non rifatto).
Il dato OAP salvato arriva a dicembre 2025: si calcola solo il 2025. Importa prova.py e p47_comune.py senza modificarli.
Lancio: python3 -m stock.ricerca.prova_047.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.chiuso_gruppo_c import misura_mensile
from stock.ricerca.prova_047 import p47_comune as pc
from stock.ricerca.prova_047 import prova as p

M, VER = "M3", "V-B"
VERSIONE = f"{M}|{VER} (50 segnali, pesi 1995-2015, scala vol 10%, costo 0,30% al mese)"


def main() -> None:
    g.sposta_fine()
    pesi = pd.read_csv(p.QUI / "pesi.csv")
    pm = pesi[(pesi.versione == VER) & (pesi.miscela == M)]
    R = pc.carica(pc.VERSIONI[VER])
    netta = p.serie_netta(R, pm, M, p.COSTO)
    vecchia = pd.read_csv(p.QUI / "serie_mensili.csv", index_col=0, parse_dates=True)[f"{M}|{VER}"]
    com = vecchia.index.intersection(netta.index)
    scarto = float((vecchia[com] - netta[com]).abs().max())
    xc = netta[(netta.index >= g.INI) & (netta.index <= g.FIN)]
    spy = g.yahoo("SPY")["AdjClose"].astype(float).resample("ME").last().pct_change().dropna()
    riga = misura_mensile(xc, 47, VERSIONE, p.QUI, "E",
                          "Codice della prova importato (`prova.serie_netta`, `p47_comune.carica`) con i pesi di `pesi.csv` (non rifatti). Dato OAP fino a dicembre 2025: solo 12 mesi di 2025; il 2026 non c'è. "
                          "SPY: rendimento del mese allineato per mese di calendario.",
                          nota=f"scarto massimo dalla serie salvata sul 2016-2024: {scarto:.1e}; mesi 2025: {len(xc)}; 2026: 0 (non esiste)", spy_m=spy)
    print(riga)


if __name__ == "__main__":
    main()
