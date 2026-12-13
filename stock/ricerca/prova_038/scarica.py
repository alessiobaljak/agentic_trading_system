"""Prova 38: scarico dei minuti solo per i titoli-giorno con un segnale dello scanner e non già presenti (p19_min_*, p37_min_*).
Scrive stock/ricerca/dati/p38_min_<giorno>.npz ('simboli', 'barre' (n,390,6) Open High Low Close Volume PrezzoMedio, NaN = minuto senza scambi).
Lancio dalla radice:  python3 -m stock.ricerca.prova_038.scarica [--misura]"""
from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_037.scarica import STAT, _chiedi, _offset, f_min, f_p19
from stock.ricerca.prova_038 import schemi as sc

QUI = Path(__file__).parent
RIS = QUI / "risultati"


def f_p38(g):
    return dc.DATI / f"p38_min_{pd.Timestamp(g).date()}.npz"


def segnali() -> pd.DataFrame:
    t = pd.read_csv(RIS / "segnali.csv.gz", parse_dates=["g"], keep_default_na=False, na_values=[""], dtype={"simbolo": str})
    return t[t["liquido"]]


def gia_scaricati(g) -> set:
    out = set()
    for f in (f_p19(g), f_min(g)):
        if f.exists():
            out |= set(np.load(f)["simboli"].tolist())
    return out


def lavoro():
    t = segnali()
    t = t[t[sc.SCHEMI].any(axis=1)]
    return [(g, sorted(set(x["simbolo"]))) for g, x in t.groupby("g")]


def scarica_giorno(args):
    g, simboli = args
    if f_p38(g).exists():
        return g, 0
    gia = gia_scaricati(g)
    mancano = [s for s in simboli if s not in gia]
    base, off = _offset(g)
    a, b = f"{g.date()}T09:30:00{off}", f"{g.date()}T15:59:59{off}"
    barre = np.full((len(mancano), 390, 6), np.nan, np.float32)
    if mancano:
        righe = _chiedi(mancano, "1Min", a, b)
        if righe:
            ind = {s: i for i, s in enumerate(mancano)}
            d = pd.DataFrame(righe, columns=["s", "t", "o", "h", "l", "c", "v", "vw"])
            k = ((pd.to_datetime(d["t"], utc=True) - base.tz_convert("UTC")).dt.total_seconds() / 60).round().astype(int).to_numpy()
            ok = (k >= 0) & (k < 390)
            d, k = d[ok], k[ok]
            i = d["s"].map(ind).to_numpy()
            for c, nome in enumerate(["o", "h", "l", "c", "v", "vw"]):
                barre[i, k, c] = d[nome].astype(float).to_numpy()
    np.savez_compressed(f_p38(g), simboli=np.array(mancano), barre=barre)
    return g, len(mancano)


def main():
    lv = lavoro()
    print("giorni", len(lv), "titoli-giorno con segnale", sum(len(s) for _, s in lv), flush=True)
    if "--misura" in sys.argv:
        tot = sum(len([s for s in ss if s not in gia_scaricati(g)]) for g, ss in lv[::50])
        print("da scaricare (campione 1 giorno su 50, x50):", tot * 50)
        return
    t0, fatti, righe = time.time(), 0, 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        for g, n in ex.map(scarica_giorno, lv):
            fatti += 1
            righe += n
            if fatti % 100 == 0 or fatti == len(lv):
                print(f"{fatti}/{len(lv)} {g.date()} simboli-giorno {righe} richieste {STAT['richieste']} (429: {STAT['429']}) {time.time()-t0:.0f}s", flush=True)
    print("finito", fatti, f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
