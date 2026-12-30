"""Prova 319: le candele giornaliere **a pronti** di Binance (coppia in USDT) fino al 31 dicembre 2024, per il massimo di sempre prima del perpetuo.
Per ogni sigla del pannello prova la stessa sigla e quella senza il prefisso 1000 / 1000000 / 1M. Un file per coppia a pronti in `research/data/p319/<COPPIA>.csv`
(colonne: giorno dall'epoca, open, high, low, close, volume, quote_volume); l'elenco con le impronte in `trecentodiciannovesima_scarico.json`.
Uso: python3 -m research.programma7.trecentodiciannovesima_scarico"""
import hashlib
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

from research.programma6 import seconda as sc
from research.src import vault

RADICE = Path(__file__).resolve().parents[2]
DATI = RADICE / "research" / "data" / "p319"
ELENCO = Path(__file__).resolve().with_suffix(".json")
URL = "https://data-api.binance.vision/api/v3/klines"
FINE = 1735689599999                                   # 31 dicembre 2024 23:59:59.999


def coppie(simboli) -> dict:
    """{coppia a pronti da chiedere: [sigle del perpetuo]}"""
    out = {}
    for s in simboli:
        base = sc.simbolo_base(s)[0]
        senza = re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", base)
        for c in dict.fromkeys([base, senza]):
            out.setdefault(c, []).append(s)
    return out


def scarica(c: str):
    righe, da = [], 1483228800000                       # dal 1° gennaio 2017
    while da <= FINE:
        for k in range(5):
            try:
                r = requests.get(URL, params={"symbol": c, "interval": "1d", "startTime": da, "endTime": FINE, "limit": 1000}, timeout=20)
            except requests.RequestException:
                time.sleep(1 + k)
                continue
            if r.status_code == 400 and r.json().get("code") == -1121:
                return "non esiste"
            if r.status_code == 200:
                break
            time.sleep(2 + 2 * k)
        else:
            return "errore"
        x = r.json()
        if not x:
            break
        righe += x
        da = int(x[-1][0]) + 86_400_000
        if len(x) < 1000:
            break
    if not righe:
        return "vuota"
    df = pd.DataFrame([[int(k[0]) // 86_400_000, *k[1:6], k[7]] for k in righe], columns=["giorno", "open", "high", "low", "close", "volume", "quote_volume"])
    assert df["giorno"].max() <= 20088, "oltre il 31 dicembre 2024"
    f = DATI / f"{c}.csv"
    df.to_csv(f, index=False)
    return {"giorni": len(df), "dal": sc.data(int(df["giorno"].min())), "al": sc.data(int(df["giorno"].max())), "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}


def main():
    DATI.mkdir(parents=True, exist_ok=True)
    cop = coppie(vault.pannello_sviluppo()["simboli"])
    with ThreadPoolExecutor(6) as ex:
        esiti = dict(zip(cop, ex.map(scarica, cop)))
    ok = {c: e | {"perpetui": cop[c]} for c, e in esiti.items() if isinstance(e, dict)}
    no = {t: sorted(c for c, e in esiti.items() if e == t) for t in ("non esiste", "vuota", "errore")}
    ELENCO.write_text(json.dumps({"quando": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "fonte": URL, "fine": "2024-12-31", "coppie": ok} | no, indent=1, ensure_ascii=False) + "\n")
    print("coppie scaricate", len(ok), {k: len(v) for k, v in no.items()}, "ultimo giorno", max(e["al"] for e in ok.values()), "primo", min(e["dal"] for e in ok.values()))
    print("errori:", no["errore"])


if __name__ == "__main__":
    main()
