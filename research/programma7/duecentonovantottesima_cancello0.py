"""Prova 298, sola verifica: cancello 0 (eventi, giorni, ora d'entrata, posizioni saltate; lo stesso per il gruppo di controllo).
Nessun rendimento dopo il segnale: dell'ora d'entrata si guarda solo se l'apertura esiste. Usa le scelte proposte in
verifica_duecentonovantottesima.md. Uso (dalla radice del repo):
    python3 -m research.programma7.duecentonovantottesima_cancello0
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd

from research.programma6 import seconda as sc, terza as te
from research.programma7 import prima as pr
from research.src import vault

K, FIN, MIN_MONETE, MIN_GIORNI, SOGLIA_F, MASSIMO = 1.5, 30, 70, 25, -0.0003, 10
PRIMO, ULTIMO = sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 29)


def main() -> None:
    t = time.time()
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    sim = pan["simboli"]
    giorni = np.arange(PRIMO - FIN, ULTIMO + 1)
    nd = len(giorni)
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    usate = [int(j) for j in np.flatnonzero(Ud.any(axis=0))]
    idx = np.arange(giorni[0] * 24, (giorni[-1] + 1) * 24)
    ret = np.full((len(usate), nd, 24), np.nan, np.float64)     # rendimento dall'apertura delle 00:00 a ogni chiusura
    apre = np.zeros((len(usate), nd, 24), bool)                 # esiste l'apertura dell'ora
    F24 = np.full((len(usate), nd), np.nan)                     # somma dei pagamenti (d-1 00:00, d 00:00]
    senza_ore, senza_funding, rilanciate = [], [], 0
    for a, j in enumerate(usate):
        s = sim[j]
        base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
        o = vault.ore_sviluppo(s)
        if len(o):
            if dal is not None:
                rilanciate += int((o.index < dal * 24).any())
                o = o[o.index >= dal * 24]
            x = o[["open", "close"]].reindex(idx).to_numpy(float).reshape(nd, 24, 2)
            apre[a] = np.isfinite(x[:, :, 0])
            c = pd.DataFrame(x[:, :, 1]).ffill(axis=1).to_numpy()
            o0 = x[:, 0, 0]
            ok = np.isfinite(o0) & np.isfinite(x[:, :, 1]).any(axis=1)
            r = np.where(np.isfinite(c), c, o0[:, None]) / o0[:, None] - 1
            ret[a][ok] = r[ok]
        else:
            senza_ore.append(s)
        f = sc._regolamenti(base, False)[0]
        if f.empty:
            senza_funding.append(s)
            continue
        m = (f["ts"].to_numpy(np.int64) + 30_000) // 60_000
        k = m < (vault.GIORNO_FINE + 1) * 1440
        if dal is not None:
            k &= m >= dal * 1440
        if al is not None:
            k &= m < al * 1440
        ordine = np.argsort(m[k], kind="stable")
        m, v = m[k][ordine], f["tasso"].to_numpy(float)[k][ordine]
        cum = np.concatenate([[0.0], np.cumsum(v)])
        lo = np.searchsorted(m, (giorni - 1) * 1440, "right")
        hi = np.searchsorted(m, giorni * 1440, "right")
        F24[a] = np.where(hi > lo, np.round(cum[hi] - cum[lo], 10), np.nan)

    pos = {j: a for a, j in enumerate(usate)}
    mediana = np.full((nd, 24), np.nan)
    n_monete = np.zeros(nd, int)
    for k in range(nd):
        v = ret[[pos[int(j)] for j in np.flatnonzero(Ud[k])], k]
        v = v[np.isfinite(v[:, 0])]
        n_monete[k] = len(v)
        if len(v) >= MIN_MONETE:
            mediana[k] = np.median(v, axis=0)
    ecc = ret - mediana[None, :, :]
    giornaliero = ecc[:, :, 23]
    soglia = np.full((len(usate), nd), np.nan)
    for k in range(FIN, nd):
        p = giornaliero[:, k - FIN:k]
        n = np.isfinite(p).sum(axis=1)
        for a in np.flatnonzero(n >= MIN_GIORNI):
            q = p[a][np.isfinite(p[a])]
            soglia[a, k] = q.mean() + K * q.std(ddof=1)

    ev = {"SQ": [], "controllo": []}
    solo23 = {"SQ": 0, "controllo": 0}
    senza_entrata = {"SQ": 0, "controllo": 0}
    affollati = valutabili = 0
    for k in range(FIN, nd):
        for j in np.flatnonzero(Ud[k]):
            a = pos[int(j)]
            f = F24[a, k]
            gruppo = "SQ" if f <= SOGLIA_F + 1e-12 else ("controllo" if f >= 0 else None)     # nan: nessuno dei due
            affollati += gruppo == "SQ"
            if gruppo is None or not np.isfinite(soglia[a, k]) or not np.isfinite(ecc[a, k, 0]):
                continue
            valutabili += gruppo == "SQ"
            h = np.flatnonzero((ecc[a, k] > soglia[a, k]) & (ret[a, k] > 0))
            if not len(h):
                continue
            h = int(h[0])
            if h == 23:
                solo23[gruppo] += 1
            elif not apre[a, k, h + 1]:
                senza_entrata[gruppo] += 1
            else:
                ev[gruppo].append((int(giorni[k]), h, float(f), sim[int(j)]))

    anno = lambda g: pd.Timestamp(g * 86400, unit="s").year
    print(f"monete usate {len(usate)} | senza ore {len(senza_ore)} {senza_ore[:5]} | senza funding {len(senza_funding)} {senza_funding[:5]}"
          f" | rilanciate con ore di prima tolte {rilanciate} | giorni con mediana assente {int((n_monete[FIN:] < MIN_MONETE).sum())} (min monete {n_monete[FIN:].min()})")
    print(f"moneta-giorno affollati {affollati}, di cui con soglia e prezzo {valutabili}")
    for nome, lista in ev.items():
        tutti = pd.DataFrame(lista, columns=["g", "h", "f", "s"]).sort_values(["g", "h", "f", "s"])
        presi = tutti.groupby("g").head(MASSIMO)
        for etichetta, x in (("senza tetto", tutti), ("con tetto 10", presi)):
            a = x["g"].map(anno)
            ne = {int(k): int(v) for k, v in a.value_counts().sort_index().items()}
            ng = {int(k): int(v) for k, v in x.groupby(a)["g"].nunique().items()}
            print(f"{nome} {etichetta}: eventi {len(x)} {ne} | giorni {x['g'].nunique()} {ng} | monete {x['s'].nunique()}"
                  f" | ora d'entrata media {(x['h'] + 1).mean():.1f} mediana {(x['h'] + 1).median():.0f} | BTC {(x['s'] == 'BTCUSDT').sum()}")
        per_g = tutti.groupby("g").size()
        print(f"{nome}: saltate {len(tutti) - len(presi)} in {int((per_g > MASSIMO).sum())} giorni (massimo {per_g.max()} in un giorno)"
              f" | prima ora alle 23 {solo23[nome]} | senza apertura d'entrata {senza_entrata[nome]}")
    print(f"tempo {time.time() - t:.0f}s")


if __name__ == "__main__":
    main()
