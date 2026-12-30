"""Scarico della sessione principale per la prova 332: candele giornaliere **a pronti** di tutte le coppie in Bitcoin (`<X>BTC`) e di BTCUSDT, agosto 2017 - dicembre 2020 (data.binance.vision).
Un file per coppia in `research/data/p332/<COPPIA>.csv`; elenco e impronte in `trecentotrentaduesima_scarico.json`. Riusa le funzioni di `trecentoventesima_scarico.py`.
Uso: python3 -m research.programma7.trecentotrentaduesima_scarico"""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from research.programma7 import trecentoventesima_scarico as sca

ELENCO = Path(__file__).resolve().with_suffix(".json")
PRE = "data/spot/monthly/klines/"


def main():
    voluti = {str(m) for m in pd.period_range("2017-08", "2020-12", freq="M")}
    sim = sorted(x[len(PRE):].strip("/") for x in sca.elenco(PRE, "Prefix"))
    coppie = [s for s in sim if s.endswith("BTC")] + ["BTCUSDT"]
    with ThreadPoolExecutor(12) as ex:
        file = dict(zip(coppie, ex.map(lambda c: [k for k in sca.elenco(f"{PRE}{c}/1d/", "Key") if k.endswith(".zip") and k[-11:-4] in voluti], coppie)))
        tutti = [(c, f) for c, l in file.items() for f in l]
        print("coppie con dati", sum(bool(l) for l in file.values()), "file", len(tutti), flush=True)
        pezzi = {}
        for (c, f), d in zip(tutti, ex.map(lambda x: sca.leggi(f"{sca.FILE}/{x[1]}"), tutti)):
            assert d is not None, f
            pezzi.setdefault(c, []).append(d)
    r = {c: sca.salva(p, sca.RADICE / "research" / "data" / "p332" / f"{c}.csv") | {"file": len(p)} for c, p in pezzi.items()}
    assert max(x["al"] for x in r.values()) <= "2020-12-31"
    ELENCO.write_text(json.dumps({"quando": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "coppie": r}, indent=1, ensure_ascii=False) + "\n")
    print("coppie", len(r), "righe", sum(x["righe"] for x in r.values()), "dal", min(x["dal"] for x in r.values()), "al", max(x["al"] for x in r.values()))


if __name__ == "__main__":
    main()
