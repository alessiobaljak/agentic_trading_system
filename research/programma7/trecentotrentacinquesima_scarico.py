"""Scarico della sessione principale per il secondo controllo della prova 335: le stesse candele giornaliere a pronti della 332 (coppie in Bitcoin e BTCUSDT, agosto 2017 - dicembre 2020) con in più
gli **acquisti a mercato** (`taker_buy_quote_volume`). Un file per coppia in `research/data/p335/<COPPIA>.csv` (open_time in ms, close, quote_volume, taker_buy_quote_volume); elenco in
`trecentotrentacinquesima_scarico.json`. Uso: python3 -m research.programma7.trecentotrentacinquesima_scarico"""
import hashlib
import io
import json
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from research.programma7 import trecentoventesima_scarico as sca

ELENCO = Path(__file__).resolve().with_suffix(".json")
DATI = sca.RADICE / "research" / "data" / "p335"
COL = {0: "open_time", 4: "close", 7: "quote_volume", 10: "taker_buy_quote_volume"}


def leggi(url):
    r = sca.chiedi(url)
    z = zipfile.ZipFile(io.BytesIO(r.content))
    d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=list(COL), low_memory=False).rename(columns=COL)
    return d[pd.to_numeric(d["open_time"], errors="coerce").notna()].astype(float).astype({"open_time": "int64"})


def main():
    DATI.mkdir(parents=True, exist_ok=True)
    noti = json.loads((ELENCO.parent / "trecentotrentaduesima_scarico.json").read_text())["coppie"]
    voluti = {str(m) for m in pd.period_range("2017-08", "2020-12", freq="M")}
    pre = "data/spot/monthly/klines/"
    with ThreadPoolExecutor(12) as ex:
        file = dict(zip(noti, ex.map(lambda c: [k for k in sca.elenco(f"{pre}{c}/1d/", "Key") if k.endswith(".zip") and k[-11:-4] in voluti], noti)))
        tutti = [(c, f) for c, l in file.items() for f in l]
        pezzi = {}
        for (c, _), d in zip(tutti, ex.map(lambda x: leggi(f"{sca.FILE}/{x[1]}"), tutti)):
            pezzi.setdefault(c, []).append(d)
    r = {}
    for c, p in pezzi.items():
        d = pd.concat(p, ignore_index=True).drop_duplicates("open_time").sort_values("open_time")
        d.to_csv(DATI / f"{c}.csv", index=False)
        r[c] = {"righe": len(d), "file": len(p), "sha256": hashlib.sha256((DATI / f"{c}.csv").read_bytes()).hexdigest()}
        assert len(d) == noti[c]["righe"] and d["open_time"].max() < 1609459200000, c
    ELENCO.write_text(json.dumps({"quando": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "coppie": r}, indent=1, ensure_ascii=False) + "\n")
    print("coppie", len(r), "file", len(tutti), "righe", sum(x["righe"] for x in r.values()))


if __name__ == "__main__":
    main()
