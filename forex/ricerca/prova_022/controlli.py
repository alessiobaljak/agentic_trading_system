"""Controllo 1: niente futuro. (a) modello di ogni anno con i dati da quell'anno cancellati o rovinati; (b) righe rifatte con i soli prezzi prima del taglio."""
import numpy as np
from forex.ricerca.prova_022.comune import *
from forex.ricerca.prova_022.modello import costruisci, impara
from forex.ricerca.prova_022.carica import tabelle
from forex.ricerca.prova_022.prepara import tagli
from forex.ricerca.coppie import PRINCIPALI, INCROCI

GRUPPO = set(PRINCIPALI + INCROCI)


def guasta(tab, dur, anno, modo, rng):
    out = {}
    for c, (t, g) in tab.items():
        k = np.searchsorted(t["slot"], primo_giorno(anno) * (24 // dur))
        q = np.searchsorted(g["g"], primo_giorno(anno))
        if modo == "cancella":
            out[c] = ({n: v[:k] for n, v in t.items()}, {n: v[:q] for n, v in g.items()})
        else:
            f = rng.uniform(0.5, 1.5, len(t["slot"]) - k).astype(np.float32)
            nt = {n: (np.concatenate([v[:k], v[k:] * f]) if n in "ohlc" else v) for n, v in t.items()}
            fg = rng.uniform(0.5, 1.5, len(g["g"]) - q).astype(np.float32)
            ng = {n: (np.concatenate([v[:q], v[q:] * fg]) if n in "HL" else v) for n, v in g.items()}
            out[c] = (nt, ng)
    return out


def main():
    rng = np.random.default_rng(SEME)
    for dur, versioni in ((4, ("A", "C")), (1, ("B",))):
        tab = tabelle(dur)
        R = costruisci(tab, dur)
        veri = {v: impara(R, dur, v, GRUPPO) for v in versioni}
        righe = diverse = mancanti = 0
        for j, s in enumerate(tagli()[dur]):
            T = costruisci(tabelle(dur, j), dur, [s])
            for c in R:
                i = np.flatnonzero(R[c]["slot"] == s)
                n = len(T[c]["slot"]) if c in T else 0
                if len(i) != n:
                    mancanti += 1
                elif n:
                    righe += 1
                    uguale = np.allclose(T[c]["X"][0], R[c]["X"][i[0]], atol=1e-4, rtol=1e-4) and np.isclose(T[c]["passo"][0], R[c]["passo"][i[0]], rtol=1e-6)
                    diverse += not uguale
        print(f"durata {dur}: tagli, righe confrontate {righe}, diverse {diverse}, presenti da una parte sola {mancanti}", flush=True)
        del R
        male = fatti = 0
        for anno in ANNI:
            for modo in ("cancella", "rovina"):
                G = costruisci(guasta(tab, dur, anno, modo, rng), dur)
                for v in versioni:
                    m, u = impara(G, dur, v, GRUPPO)[anno], veri[v][anno]
                    fatti += 1
                    male += not all(np.array_equal(m[k], u[k]) for k in ("w", "mu", "sd", "soglia", "N"))
                del G
        print(f"durata {dur}: modelli confrontati (anno, modo, versione) {fatti}, diversi {male}", flush=True)


if __name__ == "__main__":
    main()
