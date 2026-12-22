"""Scarica in prova_145/dati/ i minuti dello SPY (Alpaca, rettificati e grezzi), le barre giornaliere rettificate e il calendario delle
sedute 2016-2024. Niente dopo il 31/12/2024. Lancio: python3 -W ignore -m stock.ricerca.prova_145.scarica"""
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import dati_comuni
from stock.ricerca.vault import controlla_serie

QUI = Path(__file__).resolve().parent
dati_comuni.DATI = QUI / "dati"          # le copie nuove restano nella cartella della prova


def main():
    dati_comuni.DATI.mkdir(exist_ok=True)
    trimestri = pd.date_range("2016-01-01", "2025-01-01", freq="QS")
    for tipo in ("all", "raw"):
        pezzi = []
        for ini, fin in zip(trimestri[:-1], trimestri[1:]):
            d = dati_comuni.barre_alpaca("SPY", "1Min", ini.strftime("%Y-%m-%d"), fin.strftime("%Y-%m-%d"), tipo)
            mi = d.index.hour * 60 + d.index.minute
            pezzi.append(d[(mi >= 9 * 60 + 30) & (mi < 16 * 60)][["Open", "Close"]])
        m = pd.concat(pezzi)
        m = m[~m.index.duplicated()].sort_index()
        controlla_serie(m, prova=145)
        m.to_csv(QUI / "dati" / f"spy_minuti_{tipo}.csv.gz")
        print(tipo, len(m), "minuti", m.index.min(), m.index.max())
    g = dati_comuni.barre_alpaca("SPY", "1Day", "2016-01-01", "2025-01-01", "all")
    print("giornaliere", len(g))
    r = requests.get("https://paper-api.alpaca.markets/v2/calendar", params={"start": "2016-01-01", "end": "2024-12-31"}, timeout=60)
    r.raise_for_status()
    c = pd.DataFrame(r.json())[["date", "open", "close"]]
    c.to_csv(QUI / "dati" / "calendario.csv", index=False)
    print("sedute", len(c), "mezze", int((c.close < "16:00").sum()))


if __name__ == "__main__":
    main()
