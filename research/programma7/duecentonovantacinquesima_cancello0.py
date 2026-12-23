"""Prova 295, sola verifica: copertura delle candele a 1 ora e cancello 0 (giorni di segnale e ora). Nessun rendimento dopo il segnale.
Usa le scelte proposte in verifica_duecentonovantacinquesima.md. Uso (dalla radice del repo):
    python3 -m research.programma7.duecentonovantacinquesima_cancello0
"""
from __future__ import annotations

import time
import warnings

import numpy as np
import pandas as pd

from research.programma6 import seconda as sc, terza as te
from research.programma7 import prima as pr
from research.src import vault

K, FIN, PANIERE, MIN_MONETE, MIN_GIORNI = 1.5, 30, 20, 15, 25
PRIMO, ULTIMO = sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 29)


def main() -> None:
    t = time.time()
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    sim, t0 = pan["simboli"], int(pan["t0"])
    giorni = np.arange(PRIMO - FIN, ULTIMO + 1)
    nd = len(giorni)
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    V = pan["quote_volume"]
    scelte = []
    for k, g in enumerate(giorni):
        i = g - t0
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            vm = np.nan_to_num(np.nanmean(V[i - FIN:i], axis=0))
        c = np.flatnonzero(Ud[k])
        scelte.append(c[np.argsort(-vm[c], kind="stable")][:PANIERE])
    usate = sorted({int(j) for s in scelte for j in s} | {sim.index("BTCUSDT"), sim.index("ETHUSDT")})
    idx = np.arange(giorni[0] * 24, (giorni[-1] + 1) * 24)
    O, C = {}, {}
    for j in usate:
        o = vault.ore_sviluppo(sim[j])
        a = o[["open", "close"]].reindex(idx).to_numpy(float).reshape(nd, 24, 2) if len(o) else np.full((nd, 24, 2), np.nan)
        O[j], C[j] = a[:, 0, 0], a[:, :, 1]

    def percorso(k, j):
        """Rendimento dall'apertura delle 00:00 a ogni chiusura oraria (chiusure mancanti = ultima vista)."""
        o0 = O[j][k]
        if not np.isfinite(o0) or not np.isfinite(C[j][k]).any():
            return None
        return pd.Series(C[j][k]).ffill().fillna(o0).to_numpy() / o0 - 1

    n_validi = np.zeros(nd, int)
    tutte24 = np.zeros(nd, int)
    P = {"BTC": [], "ETH": [], "paniere": []}
    for k in range(nd):
        for nome, j in (("BTC", sim.index("BTCUSDT")), ("ETH", sim.index("ETHUSDT"))):
            P[nome].append(percorso(k, j))
        v = [percorso(k, int(j)) for j in scelte[k]]
        v = [x for x in v if x is not None]
        n_validi[k] = len(v)
        tutte24[k] = sum(bool(np.isfinite(C[int(j)][k]).all()) for j in scelte[k])
        P["paniere"].append(np.mean(v, axis=0) if len(v) >= MIN_MONETE else None)

    ev = {}
    for nome, p in P.items():
        r = np.array([np.nan if x is None else x[23] for x in p])
        out, senza_soglia = {}, 0
        for k in range(FIN, nd):
            prima = r[k - FIN:k]
            prima = prima[np.isfinite(prima)]
            if p[k] is None or len(prima) < MIN_GIORNI:
                senza_soglia += 1
                continue
            sopra = np.flatnonzero(p[k] > prima.mean() + K * prima.std(ddof=1))
            if len(sopra):
                out[int(giorni[k])] = int(sopra[0])
        ev[nome] = (out, senza_soglia)

    anno = lambda g: pd.Timestamp(g * 86400, unit="s").year
    righe = ((giorni >= PRIMO))
    s = slice(FIN, None)
    mancanti = {nome: int(sum((~np.isfinite(C[sim.index(nome + "USDT")][s])).sum() for _ in [0])) for nome in ("BTC", "ETH")}
    nessun = sorted({sim[int(j)] for k in range(FIN, nd) for j in scelte[k] if not np.isfinite(O[int(j)][k])})
    buchi = int(sum(PANIERE - tutte24[k] for k in range(FIN, nd)))
    print(f"giorni {righe.sum()} | monete usate {len(usate)} | ore mancanti BTC {mancanti['BTC']} ETH {mancanti['ETH']}")
    print(f"paniere: monete per giorno min {min(len(x) for x in scelte[FIN:])} | con apertura 00:00 min {n_validi[s].min()} | giorni con meno di 20 valide {(n_validi[s] < 20).sum()}"
          f" | monete-giorno senza tutte le 24 ore {buchi} | monete senza apertura in qualche giorno {len(nessun)} {nessun[:6]}")
    sett = ev["BTC"][0].keys() | ev["ETH"][0].keys()
    for nome, chiavi in (("GF-A (BTC)", ["BTC"]), ("GF-A (ETH)", ["ETH"]), ("GF-A (giorni, almeno una)", ["BTC", "ETH"]), ("GF-B e GF-C (paniere)", ["paniere"])):
        tutti = {}
        ore = []
        for c in chiavi:
            for g, h in ev[c][0].items():
                if h <= 22:
                    tutti[g] = True
                    ore.append(h + 1)
        a = pd.Series([anno(g) for g in tutti]).value_counts().sort_index()
        solo23 = sum(h == 23 for c in chiavi for h in ev[c][0].values())
        print(f"{nome}: giorni {len(tutti)} per anno {dict(a.items())} | ora d'entrata media {np.mean(ore):.1f} mediana {np.median(ore):.0f} | solo alle 23 {solo23}"
              f" | giorni senza soglia {max(ev[c][1] for c in chiavi)}")
    # variante C: posizioni unite (un segnale mentre si e' dentro sposta l'uscita)
    fine, pos, dur = -1, 0, []
    for g, h in sorted(ev["paniere"][0].items()):
        if h > 22:
            continue
        if g < fine:
            fine = g + 2
            dur[-1] = fine - inizio
        else:
            inizio, fine = g, g + 2
            pos += 1
            dur.append(2)
    print(f"GF-C: posizioni distinte {pos}, giorni di calendario per posizione media {np.mean(dur):.2f} massima {max(dur)}")
    print(f"tempo {time.time() - t:.0f}s")


if __name__ == "__main__":
    main()
