#!/usr/bin/env python3
"""Audit della prova 314: dall'archivio pubblico, per le entrate di B (mai dopo il 31 dicembre 2024), gli scambi aggregati (aggTrades) dal minuto
prima dell'entrata al minuto d'uscita, letti in corrente e fermati li' (non si scarica il file intero), e le candele da 1 minuto del giorno.
Ordine: le 114 uscite sopra l'obiettivo, le 60 entrate migliori, le 40 peggiori, poi le altre a caso (seme 314), fino al tetto di byte.
Uso: python3 -I audits/repro/prova314_scambi_2026-12-30.py CARTELLA TETTO_GB"""
import io
import sys
import threading
import time
import urllib.error
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[2] / "research/programma7/risultati_trecentoquattordicesima"
CART, TETTO = Path(sys.argv[1]), float(sys.argv[2]) * 1e9
CART.mkdir(parents=True, exist_ok=True)
B = "https://data.binance.vision/data/futures/um/daily/"
d = pd.read_csv(R / "operazioni_B.csv.gz")
d["g"] = pd.to_datetime(d.entrata_utc_minuto * 60, unit="s").dt.strftime("%Y-%m-%d")
d["usd"] = d.valore * d.netto
assert d.g.max() <= "2024-12-31"
sopra = d.index[d.uscita == "obiettivo a mercato"].tolist()
su = d.usd.sort_values(ascending=False).index[:60].tolist()
giu = d.usd.sort_values().index[:40].tolist()
prio = list(dict.fromkeys(sopra + su + giu))
caso = [i for i in np.random.default_rng(314).permutation(d.index).tolist()]
strato = {i: ("sopra" if i in set(sopra) else "migliori" if i in set(su) else "peggiori") for i in prio}
ordine = prio + [i for i in caso if i not in strato]
usati, luc = [0], threading.Lock()


def klines(i):
    r = d.loc[i]
    f = CART / f"k_{i}.csv"
    if f.exists():
        return
    u = B + f"klines/{r.moneta}/1m/{r.moneta}-1m-{r.g}.zip"
    for k in range(5):
        try:
            b = urllib.request.urlopen(u, timeout=60).read()
            with luc:
                usati[0] += len(b)
            z = zipfile.ZipFile(io.BytesIO(b))
            f.write_bytes(z.read(z.namelist()[0]))
            return
        except urllib.error.HTTPError as e:
            if e.code == 404:
                f.write_text("")
                return
        except Exception:
            time.sleep(1 + k)


def scambi(i):
    r = d.loc[i]
    f = CART / f"a_{i}.npy"
    if f.exists() or usati[0] > TETTO:
        return
    u = B + f"aggTrades/{r.moneta}/{r.moneta}-aggTrades-{r.g}.zip"
    da, a = (r.entrata_utc_minuto - 1) * 60000, (max(r.uscita_utc_minuto, r.entrata_utc_minuto) + 2) * 60000
    for k in range(4):
        try:
            with urllib.request.urlopen(u, timeout=60) as h:
                testa = h.read(30)
                assert testa[:4] == b"PK\x03\x04"
                h.read(int.from_bytes(testa[26:28], "little") + int.from_bytes(testa[28:30], "little"))
                z, resto, righe, letti, fine = zlib.decompressobj(-15), b"", [], 30, False
                while not fine:
                    b = h.read(1 << 18)
                    if not b:
                        t = resto + z.flush()
                        b2 = t
                    else:
                        letti += len(b)
                        t = resto + z.decompress(b)
                        c = t.rfind(b"\n")
                        t, resto = t[:c + 1], t[c + 1:]
                        b2 = t
                    if b2:
                        x = pd.read_csv(io.BytesIO(b2), header=None, dtype=str)
                        x = x[x[0].str.isdigit()]
                        if len(x):
                            tt = x[5].astype(np.int64).to_numpy()
                            tt = np.where(tt > 10 ** 14, tt // 1000, tt)
                            s = (tt >= da) & (tt < a)
                            if s.any():
                                righe.append(np.column_stack([tt[s].astype(float), x[1][s].astype(float), x[2][s].astype(float),
                                                              x[6][s].str.lower().eq("true").to_numpy(float)]))
                            fine = tt[-1] >= a
                    if not b:
                        fine = True
            with luc:
                usati[0] += letti
            np.save(f, np.vstack(righe) if righe else np.zeros((0, 4)))
            return
        except Exception as e:
            err = e
            time.sleep(1 + 2 * k)
    print("errore", i, r.moneta, r.g, repr(err)[:120], flush=True)


t0 = time.time()
with ThreadPoolExecutor(12) as p:
    list(p.map(klines, d.index.tolist()))
print("candele", round(time.time() - t0), "s", usati[0] / 1e6, "MB", flush=True)
with ThreadPoolExecutor(6) as p:
    for k, _ in enumerate(p.map(scambi, ordine)):
        if k % 100 == 0:
            print(k, round(usati[0] / 1e9, 2), "GB", round(time.time() - t0), "s", flush=True)
pd.DataFrame({"i": ordine, "strato": [strato.get(i, "caso") for i in ordine]}).to_csv(CART / "ordine.csv", index=False)
print("fatto", len(list(CART.glob("a_*.npy"))), "entrate con gli scambi,", round(usati[0] / 1e9, 2), "GB")
