"""Quanta parte della classifica 2016 ha un prezzo Yahoo il 29/5/2015 (regola fissata in AMBIGUITA.md, punto 7). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_253.copertura_2015"""
import logging

import pandas as pd
import yfinance as yf

from stock.ricerca.prova_253.scarica import DATI, QUI

logging.getLogger("yfinance").setLevel(logging.CRITICAL)


def main():
    y = pd.read_parquet(DATI / "classifica_2016.parquet")
    y = y[y.posizione <= 3000]
    A = pd.read_parquet(DATI / "azioni.parquet")
    vecchi = set(A.cik[A.accettato < "2015-05-29 16:00"])
    z = y[y.cik.isin(vecchi)]
    f = DATI / "yahoo_2015.parquet"
    if f.exists():
        d = pd.read_parquet(f)
    else:
        P = []
        simboli = [s.replace(".", "-") for s in z.sim]
        for i in range(0, len(simboli), 200):
            x = yf.download(simboli[i:i + 200], start="2015-05-29", end="2015-05-30", auto_adjust=False, progress=False, threads=4)
            if len(x):
                P.append(x["Close"].iloc[0].dropna())
        d = pd.concat(P).rename("chiusura").reset_index().rename(columns={"index": "sim", "Ticker": "sim"})
        d.to_parquet(f)
    hanno = set(d.sim.str.replace("-", ".", regex=False))
    q = z.sim.isin(hanno).mean()
    r = pd.DataFrame([dict(classificate_2016_nelle_3000=len(y), con_deposito_prima_del_29_5_2015=len(z), con_prezzo_yahoo=int(z.sim.isin(hanno).sum()), quota=round(float(q), 4), soglia=0.90)])
    r.to_csv(QUI / "copertura_2015.csv", index=False)
    print(r.T.to_string(header=False))


if __name__ == "__main__":
    main()
