#!/usr/bin/env python3
"""Audit della prova 314: dimensione dei file giornalieri aggTrades dell'archivio pubblico per le entrate di B (sola intestazione, niente dati).
Uso: python3 -I audits/repro/prova314_misura_2026-12-30.py USCITA.csv"""
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[2] / "research/programma7/risultati_trecentoquattordicesima"
d = pd.read_csv(R / "operazioni_B.csv.gz")
d["g"] = pd.to_datetime(d.entrata_utc_minuto * 60, unit="s").dt.strftime("%Y-%m-%d")
assert d.g.max() <= "2024-12-31"
def uno(x):
    u = f"https://data.binance.vision/data/futures/um/daily/aggTrades/{x[0]}/{x[0]}-aggTrades-{x[1]}.zip"
    for _ in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=30) as r:
                return int(r.headers["Content-Length"])
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return -1
        except Exception:
            pass
    return -2
el = sorted(set(zip(d.moneta, d.g)))
with ThreadPoolExecutor(16) as p:
    b = list(p.map(uno, el))
o = pd.DataFrame(el, columns=["moneta", "g"]).assign(byte=b)
o.to_csv(sys.argv[1], index=False)
print(len(o), "file; mancanti", (o.byte == -1).sum(), "errori", (o.byte == -2).sum(), "GB", o.byte[o.byte > 0].sum() / 1e9)
print(o.byte[o.byte > 0].describe(percentiles=[.1, .25, .5, .75, .9]).round(0).to_string())
