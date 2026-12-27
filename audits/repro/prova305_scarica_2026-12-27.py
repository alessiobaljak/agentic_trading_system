#!/usr/bin/env python3
"""Audit della prova 305 (27 dicembre 2026): scarica dall'archivio pubblico di Binance i file giornalieri da 1 minuto delle monete e dei giorni
in cui le varianti hanno un acquisto o un'uscita (mai dopo il 31 dicembre 2024), in una cartella temporanea fuori dal repository. In casa i minuti
partono dal giugno 2025, quindi per il periodo di sviluppo non ce n'e' nessuno.
Uso: python3 -I audits/repro/prova305_scarica_2026-12-27.py CARTELLA B,C,A
"""
import io
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

RADICE = Path(__file__).resolve().parents[2]
R = RADICE / "research/programma7/risultati_trecentocinquesima"
URL = "https://data.binance.vision/data/futures/um/daily/klines/{s}/1m/{s}-1m-{g}.zip"
H = {"A": 4, "B": 4, "C": 24}


def elenco(v):
    d = pd.read_csv(R / f"elenco_eseguiti_OA-{v}.csv.gz", usecols=["ora", "moneta"])
    t = pd.to_datetime(d.ora)
    s = set(zip(d.moneta, t.dt.strftime("%Y-%m-%d"))) | set(zip(d.moneta, (t + pd.Timedelta(hours=H[v] + 1, minutes=59)).dt.strftime("%Y-%m-%d")))
    return sorted(x for x in s if x[1] <= "2024-12-31")


def uno(x, cart):
    s, g = x
    f = cart / f"{s}-1m-{g}.zip"
    if f.exists() or f.with_suffix(".404").exists():
        return 0
    base = s.split("_prima_del_")[0]
    for k in range(5):
        try:
            with urllib.request.urlopen(URL.format(s=base, g=g), timeout=60) as r:
                b = r.read()
            zipfile.ZipFile(io.BytesIO(b)).testzip()
            f.write_bytes(b)
            return 1
        except urllib.error.HTTPError as e:
            if e.code == 404:
                f.with_suffix(".404").write_text("")
                return 0
        except Exception:
            pass
        time.sleep(1 + 2 * k)
    return -1


if __name__ == "__main__":
    cart = Path(sys.argv[1])
    cart.mkdir(parents=True, exist_ok=True)
    fatti = set()
    for v in sys.argv[2].split(","):
        el = [x for x in elenco(v) if x not in fatti]
        fatti |= set(el)
        t0 = time.time()
        with ThreadPoolExecutor(32) as ex:
            r = list(ex.map(lambda x: uno(x, cart), el))
        print(v, len(el), "scaricati", r.count(1), "gia' presenti o assenti", r.count(0), "falliti", r.count(-1), f"{time.time() - t0:.0f}s", flush=True)
    print("404:", len(list(cart.glob("*.404"))))
