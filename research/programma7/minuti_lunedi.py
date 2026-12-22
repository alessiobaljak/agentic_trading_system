"""Le candele da 1 minuto dalle 00:00 alle 01:00 UTC del lunedì, per ogni moneta che F5 cambia quel lunedì (prove 290 e 292), dall'archivio pubblico di Binance.

Gli ordini di F5 con la tendenza e il tetto stanno tutti su coppie moneta-lunedì di F5 (verifica della prova 290). Ogni file di un giorno si scarica, si tengono solo i minuti
0-60 e il file non si scrive sul disco. Risultato: `research/data/minuti_lunedi/minuti_<dal>_<al>.npz` (fuori da git): `moneta`, `lunedi` (giorno dall'epoca), `ohlc` (ordini, 61, 4; NaN dove il minuto
manca), `stato` (200, 404 o altro). Riprende da dove era rimasto. Uso: python3 -m research.programma7.minuti_lunedi 2021-01-04 2024-12-30
"""
import csv
import io
import sys
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

import numpy as np
import requests

RADICE = Path(__file__).resolve().parents[2]
CARTELLA = RADICE / "research" / "data" / "minuti_lunedi"
URL = "https://data.binance.vision/data/futures/um/daily/klines/{s}/1m/{s}-1m-{g}.zip"
EPOCA = date(1970, 1, 1).toordinal()
_L = threading.local()


def coppie(dal: int, al: int) -> list:
    from research.miglioramenti.misure_f5.f5_limite_o_mercato import LEVA
    from research.programma6 import cinquantunesima as cu, ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    pan = sc.pannello()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    W = LEVA * vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, lun), np.nan), ps["U"], sig)
    D = cu.variazioni(W, ps["R"])
    return sorted((int(ps["lunedi"][w]), sc.simbolo_base(ps["simboli"][j])[0]) for w, j in zip(*np.nonzero(np.abs(D) > 1e-9)) if dal <= ps["lunedi"][w] <= al)


def uno(x):
    lun, s = x
    g = date.fromordinal(lun + EPOCA).isoformat()
    if not hasattr(_L, "s"):
        _L.s = requests.Session()
    for k in range(5):
        try:
            r = _L.s.get(URL.format(s=s, g=g), timeout=30)
            if r.status_code == 404:
                return x, 404, None
            if r.status_code == 200:
                with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                    testo = z.read(z.namelist()[0]).decode()
                out = np.full((61, 4), np.nan)
                for riga in csv.reader(io.StringIO(testo)):
                    if riga and riga[0].isdigit():
                        m = (int(riga[0]) - lun * 86_400_000) // 60_000
                        if 0 <= m <= 60:
                            out[m] = [float(v) for v in riga[1:5]]
                        elif m > 60:
                            break
                return x, 200, out
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1.5 * (k + 1))
    return x, 0, None


def salva(f, fatti):
    k = sorted(fatti)
    tmp = f.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, lunedi=np.array([a for a, _ in k]), moneta=np.array([b for _, b in k]), stato=np.array([fatti[x][0] for x in k]),
                        ohlc=np.array([fatti[x][1] if fatti[x][1] is not None else np.full((61, 4), np.nan) for x in k]))
    tmp.replace(f)


def main(dal, al):
    CARTELLA.mkdir(parents=True, exist_ok=True)
    f = CARTELLA / f"minuti_{dal}_{al}.npz"
    fatti = {}
    if f.exists():
        z = np.load(f, allow_pickle=False)
        fatti = {(int(a), str(b)): (int(c), o) for a, b, c, o in zip(z["lunedi"], z["moneta"], z["stato"], z["ohlc"]) if c in (200, 404)}
    voglio = [x for x in dict.fromkeys(coppie(date.fromisoformat(dal).toordinal() - EPOCA, date.fromisoformat(al).toordinal() - EPOCA)) if x not in fatti]
    print("già", len(fatti), "da scaricare", len(voglio), flush=True)
    t = time.time()
    with ThreadPoolExecutor(16) as ex:
        for i, r in enumerate(as_completed([ex.submit(uno, x) for x in voglio]), 1):
            x, c, o = r.result()
            fatti[x] = (c, o)
            if i % 1000 == 0:
                salva(f, fatti); print(i, "file,", round(time.time() - t), "s", flush=True)
    salva(f, fatti)
    st = [v[0] for v in fatti.values()]
    print("FINITO", {c: st.count(c) for c in set(st)}, round(time.time() - t), "s", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
