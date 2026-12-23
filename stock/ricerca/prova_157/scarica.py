"""Prova 157: barre giornaliere di Alpaca dei titoli entrati, fino al 31/12/2024, in prova_157/dati/. Le chiavi le mette il proxy (come nel codice dell'area).
Per ogni entrata si chiede il simbolo con asof = data di ingresso (la societa' che aveva quel simbolo quel giorno, con la sua storia anche sotto i nomi dopo);
accanto, senza asof (chi ha il simbolo oggi), solo per il confronto. Riprende da dove era rimasto.
    python3 -m stock.ricerca.prova_157.scarica [secondi]"""
from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.prova_157 import eventi as V

DATI = Path(__file__).resolve().parent / "dati"
URL = "https://data.alpaca.markets/v2/stocks/bars"
INIZIO, FINE = "2016-01-01", "2024-12-31"


def barre(simboli: list[str], agg: str, asof: str | None) -> list[tuple]:
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Day", "start": INIZIO, "end": FINE, "limit": 10000, "adjustment": agg, "feed": "sip"}
        if asof:
            par["asof"] = asof
        if pagina:
            par["page_token"] = pagina
        for t in range(12):
            r = requests.get(URL, params=par, timeout=30)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(3); continue
            break
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                print("rifiutato", simboli, agg, asof, r.text[:100]); return []
            m = len(simboli) // 2
            return barre(simboli[:m], agg, asof) + barre(simboli[m:], agg, asof)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["o"], b["c"], b["v"]) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def lavori() -> list[tuple]:
    x, _ = V.candidati()
    out = []
    for E, g in x.groupby("E"):
        sim = sorted(set(g["entra"]))
        for agg in ("raw", "all"):
            out.append((f"{agg}_asof{E.date()}", sim, agg, str(E.date())))
    sim = sorted(set(x["entra"]))
    for i in range(0, len(sim), 20):
        out.append((f"raw_oggi_{i // 20:03d}", sim[i:i + 20], "raw", None))
    for agg in ("raw", "all"):
        out.append((f"{agg}_oggi_extra", ["CSW", "VSXY"], agg, None))
    return out


def fai(lav: tuple) -> None:
    nome, sim, agg, asof = lav
    f = DATI / "barre" / f"{nome}.csv.gz"
    d = pd.DataFrame(barre(sim, agg, asof), columns=["simbolo", "data", "Open", "Close", "Volume"])
    assert not len(d) or d["data"].max() <= "2024-12-31"
    d.to_csv(f, index=False)


if __name__ == "__main__":
    (DATI / "barre").mkdir(parents=True, exist_ok=True)
    da_fare = [l for l in lavori() if not (DATI / "barre" / f"{l[0]}.csv.gz").exists()]
    limite = time.time() + float(sys.argv[1] if len(sys.argv) > 1 else 45)
    print("da fare", len(da_fare))
    fatti = 0
    with ThreadPoolExecutor(6) as ex:
        while da_fare and time.time() < limite:
            blocco, da_fare = da_fare[:12], da_fare[12:]
            list(ex.map(fai, blocco)); fatti += len(blocco)
    print("fatti", fatti, "restano", len(da_fare))
