"""Prova 46, periodo chiuso (17 dicembre 2026). Versione fissata: Mom6mJunk | V-B (deciles_vw), LS, costo 0,30% al mese.
Il dato openassetpricing release 2026.10 salvato in dati/p46_deciles_vw.csv.gz arriva a dicembre 2025: si calcola solo il 2025 (12 mesi); il 2026 non esiste.
Lancio: python3 -m stock.ricerca.prova_046.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.chiuso_gruppo_c import misura_mensile
from stock.ricerca.prova_046 import prova as p

SEGNALE, VER = "Mom6mJunk", "V-B"
VERSIONE = f"{SEGNALE}|{VER} deciles_vw LS, costo 0,30% al mese"


def main() -> None:
    g.sposta_fine()
    d = pd.read_csv(p.DATI / f"p46_{p.VERSIONI[VER]}.csv.gz", parse_dates=["date"])
    d = d[(d.port == "LS") & (d.signalname == SEGNALE)].set_index("date")["ret"] / 100.0
    x = d.dropna() - p.COSTO
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    spy = g.yahoo("SPY")["AdjClose"].astype(float).resample("ME").last().pct_change().dropna()
    riga = misura_mensile(xc, 46, VERSIONE, p.QUI, "E",
                          "Dato di `prova.py` (file p46_deciles_vw.csv.gz, portafoglio LS del segnale Mom6mJunk) meno il costo di `prova.COSTO` (0,30% al mese). Fine del dato: dicembre 2025, quindi solo 12 mesi di 2025; il 2026 non c'è. "
                          "SPY: Adj Close Yahoo, rendimento del mese allineato per mese di calendario (la prova allineava per data esatta e perdeva 32 mesi su 108).",
                          nota=f"dato OAP fino a {d.index.max().date()}; mesi 2025: {len(xc)}; 2026: 0 (non esiste)", spy_m=spy)
    print(riga)


if __name__ == "__main__":
    main()
