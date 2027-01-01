"""Candele per coppia su disco; tabelle troncate per il controllo sui tagli; controllo a livello di minuti sul futuro."""
import sys
from multiprocessing import Pool
import numpy as np
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_022.comune import *


def tagli():
    """Caselle scelte a caso (seme fisso) dal calendario, non dai dati."""
    r = np.random.default_rng(SEME)
    out = {}
    for dur in DURATE:
        n = 24 // dur
        s = np.arange(primo_giorno(2016) * n, primo_giorno(2025) * n)
        out[dur] = np.sort(r.choice(s[scambiabile(s, dur)], 40, replace=False))
    return out


def una(coppia):
    m = dati.minuti(coppia, range(2013, 2025))
    utc, tt = tempi(m.index)
    o, h, l, c = (m[x].to_numpy(np.float32) for x in "ohlc")
    del m
    out = {}
    base = {dur: candele(tt, o, h, l, c, dur) for dur in DURATE}
    dg = giorni(tt, h, l)
    for dur in DURATE:
        out.update({f"d{dur}_{k}": v for k, v in base[dur].items()})
    out.update({f"g_{k}": v for k, v in dg.items()})
    for dur, caselle in tagli().items():
        for j, s in enumerate(caselle):
            e = np.searchsorted(tt, s * dur * 3600)
            a = max(0, e - (900 if dur == 4 else 4000) * dur * 60)
            if e - a < 2:
                continue
            t = candele(tt[a:e], o[a:e], h[a:e], l[a:e], c[a:e], dur)
            gg = giorni(tt[a:e], h[a:e], l[a:e])
            out.update({f"t{dur}_{j}_{k}": v[-(1000 if dur == 4 else 3500):] for k, v in t.items()})
            out.update({f"t{dur}_{j}_g{k}": v[-6:] for k, v in gg.items()})
    r = np.random.default_rng(SEME + 1)
    prove = 0
    for anno in ANNI:
        inizio = primo_giorno(anno) * GIORNO
        e = np.searchsorted(tt, inizio)
        rumore = r.uniform(0.5, 1.5, len(tt) - e).astype(np.float32)
        for modo in ("cancella", "rovina"):
            if modo == "cancella":
                a = (tt[:e], o[:e], h[:e], l[:e], c[:e])
            else:
                a = (tt,) + tuple(np.concatenate([x[:e], x[e:] * rumore]) for x in (o, h, l, c))
            for dur in DURATE:
                nuovo = candele(*a, dur)
                k = np.searchsorted(base[dur]["slot"], inizio // (dur * 3600))
                for nome, v in base[dur].items():
                    assert np.array_equal(nuovo[nome][:k], v[:k]), (coppia, anno, modo, dur, nome)
            ng = giorni(a[0], a[2], a[3])
            k = np.searchsorted(dg["g"], primo_giorno(anno))
            for nome, v in dg.items():
                assert np.array_equal(ng[nome][:k], v[:k]), (coppia, anno, modo, nome)
            prove += 1
    np.savez(DATI / f"{coppia}.npz", **out)
    return coppia, prove


if __name__ == "__main__":
    DATI.mkdir(parents=True, exist_ok=True)
    with Pool(2) as p:
        r = p.map(una, TUTTE, chunksize=1)
    print(len(r), "coppie; confronti per coppia", r[0][1])
