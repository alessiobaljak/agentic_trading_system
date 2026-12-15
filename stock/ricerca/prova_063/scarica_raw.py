"""Prova 63: chiusure NON aggiustate (Alpaca, tramite il caricatore ufficiale dati_comuni.barre_alpaca) dei simboli che non sono nel file p20.
Lancio: python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_063/scarica_raw.py   (dopo prepara.py). Scrive dati/p63_raw_chiusure.csv.gz.
I simboli senza barre (Alpaca non le ha) si scrivono in risultati/raw_senza_barre.csv (e non entrano: nessun prezzo non aggiustato)."""
from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
sys.path.insert(0, str(RADICE))
from stock.ricerca import dati_comuni as dc  # noqa: E402

RIS = RADICE / "stock/ricerca/prova_063/risultati"


def uno(s: str):
    for t in range(4):
        try:
            d = dc.barre_alpaca(s, "1Day", "2015-01-01", "2024-12-31", "raw")
            if d is None or len(d) == 0:
                return s, None
            x = d[["Close"]].copy()
            x.index = x.index.tz_localize(None).normalize()
            x["simbolo"] = s
            return s, x
        except Exception as e:  # noqa: BLE001
            print("errore", s, str(e)[:100], flush=True)
            time.sleep(10)
    return s, "ERR"


def main() -> None:
    serve = pd.read_csv(RIS / "simboli_raw_da_scaricare.csv", dtype=str, keep_default_na=False)["simbolo"].tolist()
    out, vuoti, errori = [], [], []
    with ThreadPoolExecutor(3) as ex:
        for k, (s, x) in enumerate(ex.map(uno, serve)):
            if x is None:
                vuoti.append(s)
            elif isinstance(x, str):
                errori.append(s)
            else:
                out.append(x.reset_index().rename(columns={"index": "ora", "ora": "ora"}))
            if k % 100 == 0:
                print(k, "/", len(serve), time.strftime("%H:%M:%S"), flush=True)
    d = pd.concat(out)
    d.columns = ["ora", "Close", "simbolo"]
    d.to_csv(dc.DATI / "p63_raw_chiusure.csv.gz", index=False)
    pd.DataFrame({"simbolo": vuoti}).to_csv(RIS / "raw_senza_barre.csv", index=False)
    pd.DataFrame({"simbolo": errori}).to_csv(RIS / "raw_errori.csv", index=False)
    print("FINITO scaricati", len(out), "senza barre", len(vuoti), "errori", len(errori))


if __name__ == "__main__":
    main()
