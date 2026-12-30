"""Scarichi della sessione principale per le prove 320 e 321 (dati pubblici di data.binance.vision, fino a dicembre 2024 compreso; niente dal 2025).
* 320: candele giornaliere **a pronti** delle coppie in lire (`<B>TRY`) e in dollari (`<B>USDT`) delle stesse monete, ottobre 2020 - dicembre 2024: un file per coppia in `research/data/p320/<COPPIA>.csv`.
* 321: candele a 30 minuti dei perpetui BTCUSDT ed ETHUSDT, dicembre 2020 - dicembre 2024: `research/data/p321/<SIMBOLO>-30m.csv`.
Colonne: open_time (ms), open, high, low, close, volume, quote_volume. Elenco, righe e impronte in `trecentoventesima_scarico.json`.
Uso: python3 -m research.programma7.trecentoventesima_scarico [320|321]"""
import hashlib
import io
import json
import re
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

from research.programma6 import seconda as sc
from research.src import vault

RADICE = Path(__file__).resolve().parents[2]
ELENCO = Path(__file__).resolve().with_suffix(".json")
INDICE, FILE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision", "https://data.binance.vision"
COL = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume"]
FINE_MS = 1735689600000                                # 1° gennaio 2025, escluso
SES = requests.Session()
SES.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=16))


def chiedi(url, **p):
    for k in range(5):
        try:
            r = SES.get(url, params=p or None, timeout=30)
            if r.status_code in (200, 404):
                return r
        except requests.RequestException:
            pass
        time.sleep(1 + k)
    raise RuntimeError(f"non risponde: {url}")


def elenco(prefisso, tag):
    """Le voci dell'indice pubblico sotto un prefisso (`Prefix` = cartelle, `Key` = file)."""
    out, da = [], ""
    while True:
        t = chiedi(INDICE, prefix=prefisso, marker=da, **({"delimiter": "/"} if tag == "Prefix" else {})).text
        v = re.findall(rf"<{tag}>([^<]+)</{tag}>", t)
        out += [x for x in v if x != prefisso]
        if "<IsTruncated>true" not in t:
            return out
        da = (re.findall(r"<NextMarker>([^<]+)</NextMarker>", t) or [v[-1]])[0]


def mesi(da):
    return [str(m) for m in pd.period_range(da, "2024-12", freq="M")]


def leggi(url):
    r = chiedi(url)
    if r.status_code == 404:
        return None
    z = zipfile.ZipFile(io.BytesIO(r.content))
    d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=range(8), names=COL, low_memory=False)
    d = d[pd.to_numeric(d["open_time"], errors="coerce").notna()].astype(float)
    return d.astype({"open_time": "int64"})[[c for c in COL if c != "close_time"]]


def salva(pezzi, dove):
    d = pd.concat(pezzi, ignore_index=True).drop_duplicates("open_time").sort_values("open_time")
    d = d[d["open_time"] < FINE_MS]
    dove.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(dove, index=False)
    return {"righe": len(d), "dal": sc.data(int(d["open_time"].min()) // 86_400_000), "al": sc.data(int(d["open_time"].max()) // 86_400_000),
            "sha256": hashlib.sha256(dove.read_bytes()).hexdigest()}


def p320(ex):
    pre = "data/spot/monthly/klines/"
    sim = {x[len(pre):].strip("/") for x in elenco(pre, "Prefix")}
    perp = {re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", sc.simbolo_base(s)[0])[:-4] for s in vault.pannello_sviluppo()["simboli"]}
    perp |= {sc.simbolo_base(s)[0][:-4] for s in vault.pannello_sviluppo()["simboli"]}
    basi = sorted(b[:-3] for b in sim if b.endswith("TRY") and b[:-3] in perp and b[:-3] + "USDT" in sim)
    coppie = [b + q for b in basi for q in ("TRY", "USDT")]
    voluti = set(mesi("2020-10"))
    file = dict(zip(coppie, ex.map(lambda c: [k for k in elenco(f"{pre}{c}/1d/", "Key") if k.endswith(".zip") and k[-11:-4] in voluti], coppie)))
    file = {c: f for c, f in file.items() if f}
    tutti = [(c, f) for c, l in file.items() for f in l]
    print("320: coppie in lire con perpetuo", len(basi), "file", len(tutti), flush=True)
    pezzi = {}
    for (c, f), d in zip(tutti, ex.map(lambda x: leggi(f"{FILE}/{x[1]}"), tutti)):
        assert d is not None, f
        pezzi.setdefault(c, []).append(d)
    return {c: salva(p, RADICE / "research" / "data" / "p320" / f"{c}.csv") | {"file": len(p)} for c, p in pezzi.items()}


def p321(ex):
    out = {}
    for s in ("BTCUSDT", "ETHUSDT"):
        l = [f"{FILE}/data/futures/um/monthly/klines/{s}/30m/{s}-30m-{m}.zip" for m in mesi("2020-12")]
        p = list(ex.map(leggi, l))
        assert all(x is not None for x in p), [a for a, x in zip(l, p) if x is None]
        out[s] = salva(p, RADICE / "research" / "data" / "p321" / f"{s}-30m.csv") | {"file": len(p)}
    return out


def main():
    quali = sys.argv[1:] or ["321", "320"]
    tutto = json.loads(ELENCO.read_text()) if ELENCO.exists() else {}
    with ThreadPoolExecutor(12) as ex:
        for q in quali:
            r = {"320": p320, "321": p321}[q](ex)
            tutto[q] = {"quando": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "coppie": r}
            ELENCO.write_text(json.dumps(tutto, indent=1, ensure_ascii=False) + "\n")
            print(q, "coppie", len(r), "righe", sum(x["righe"] for x in r.values()), "ultimo giorno", max(x["al"] for x in r.values()), flush=True)


if __name__ == "__main__":
    main()
