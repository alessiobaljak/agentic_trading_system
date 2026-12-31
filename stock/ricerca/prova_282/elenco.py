"""Prova 282: elenco delle pause di NYSE per i 20 giorni del controllo (una richiesta al secondo al massimo).
Uso: python3 -m stock.ricerca.prova_282.elenco"""
import io, os, sys, time
import pandas as pd, requests
from stock.ricerca.prova_282.comune import *
from stock.ricerca.prova_282.scarica import giorni_controllo

URL = "https://www.nyse.com/api/trade-halts/historical/download"


def main():
    dest = D / "nyse"
    dest.mkdir(parents=True, exist_ok=True)
    righe = []
    for g in giorni_controllo():
        f = dest / f"{g:%Y%m%d}.csv"
        if not f.exists():
            r = requests.get(URL, params=dict(haltDateFrom=f"{g:%Y-%m-%d}", haltDateTo=f"{g:%Y-%m-%d}"), headers={"User-Agent": "ricerca-azioni contatto@example.com"}, timeout=60)
            r.raise_for_status()
            f.write_bytes(r.content)
            time.sleep(1.5)
        d = pd.read_csv(io.StringIO(f.read_text()))
        righe.append((f"{g:%Y-%m-%d}", len(d), int((d.Reason == "LULD pause").sum()) if len(d) else 0))
    print(righe)


if __name__ == "__main__":
    main()
