"""Le serie pubbliche della Fed di St. Louis (FRED) scaricate in `research/data/fred/` (fuori da git), lette per le prove: prima la 219
(13 dicembre 2026). Le cartelle dei dati non si leggono a mano: si leggono da qui.

* `serie(nome)`: la serie come `pd.Series` (indice: data dell'osservazione, `datetime64`; valori `float`), **tagliata al periodo di
  sviluppo** (fino a `vault.FINE_SVILUPPO`, 31 dicembre 2024) a meno che la prova sia aperta (`aperta_per=<prova>` con
  `research/vault/aperture.json`); i valori mancanti di FRED («.» o vuoti) sono tolti, non riempiti.
* `UNITA`: le unità scritte da FRED per le serie scaricate oggi (da controllare se se ne aggiungono altre).
* `scaricato_il()`: il giorno dello scarico (le serie possono essere riviste dopo).

Uso: `from research.programma7 import dati_fred as fr; nq = fr.serie("NASDAQ100")`; `python3 -m research.programma7.dati_fred` stampa il
riepilogo (prima e ultima data usabile, numero di valori), senza valori dal periodo chiuso.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from research.src import vault

RADICE = Path(__file__).resolve().parents[2]
CARTELLA = RADICE / "research" / "data" / "fred"

#: le unità delle serie come le scrive FRED (pagine delle serie): il bilancio della Fed e il conto del Tesoro in milioni di dollari,
#: i riacquisti inversi in miliardi (per sommarli ai primi si moltiplicano per 1.000).
UNITA = {
    "NASDAQ100": "indice (livello)",
    "DTWEXBGS": "indice (gennaio 2006 = 100)",
    "WALCL": "milioni di dollari (mercoledì)",
    "WTREGEN": "milioni di dollari (mercoledì)",
    "RRPONTSYD": "miliardi di dollari (giornaliera)",
}


def serie(nome: str, aperta_per: int | None = None) -> pd.Series:
    f = CARTELLA / f"{nome}.csv"
    if not f.exists():
        raise FileNotFoundError(f"{f} manca: scaricarla da https://fred.stlouisfed.org/graph/fredgraph.csv?id={nome}")
    df = pd.read_csv(f)
    data, valore = df.columns[0], df.columns[1]
    s = pd.Series(pd.to_numeric(df[valore], errors="coerce").to_numpy(), index=pd.to_datetime(df[data]), name=nome).dropna()
    if aperta_per is None:
        s = s[s.index <= pd.Timestamp(vault.FINE_SVILUPPO)]
    else:
        vault._deve_essere_aperto(aperta_per)
    return s.sort_index()


def scaricato_il() -> str:
    f = CARTELLA / "scaricato_il.txt"
    return f.read_text().strip() if f.exists() else "sconosciuto"


def main() -> int:
    print(f"scaricate il {scaricato_il()}; periodo di sviluppo fino al {vault.FINE_SVILUPPO}")
    for nome, unita in UNITA.items():
        try:
            s = serie(nome)
            print(f"{nome:10s} {unita:36s} {s.index[0].date()} .. {s.index[-1].date()}  {len(s)} valori")
        except FileNotFoundError as e:
            print(f"{nome:10s} manca ({e})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
