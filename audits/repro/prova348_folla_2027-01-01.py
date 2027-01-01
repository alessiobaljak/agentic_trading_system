#!/usr/bin/env python3
"""Audit della prova 348: quanto in fretta si riempiono insieme gli ordini (scambi veri, aggTrades). Le regole dicono «raggiunte le 10 si tolgono gli altri ordini»: qui si misura quanti altri
ordini si riempiono nei decimi di secondo e nei secondi che servono per toglierli, e cosa succede al conto.
REGOLA scritta prima di leggere: candele da 5 minuti di C con più di 10 riempimenti possibili (una posizione per moneta, riposo di 24 ore, senza limite di posti), dalla più affollata, fino al tetto.
Uso: python3 audits/repro/prova348_folla_2027-01-01.py leggi TETTO_GB | esito"""
import importlib.util
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd


def carica(nome, f):
    s = importlib.util.spec_from_file_location(nome, Path(__file__).with_name(f))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


sb = carica("sb", "prova348_scambi_2027-01-01.py")
mn = carica("mn", "prova348_minuti_2027-01-01.py")
z = mn.z
CART = z.CACHE / "folla"


def liberi(v):
    """Riempimenti possibili con una posizione per moneta e riposo di 24 ore, senza limite di posti."""
    e = mn.unisci(v)
    fermo, tieni = {}, []
    for x in e.sort_values("t").itertuples():
        if x.t > fermo.get(x.s, -1):
            fermo[x.s] = x.u + 288
            tieni.append(x.Index)
    return e.loc[tieni]


def candele():
    e = liberi("C")
    n = e.groupby("t").size()
    return e, n[n > 10].sort_values(ascending=False)


def leggi(tetto="1.7"):
    CART.mkdir(exist_ok=True)
    tetto = float(tetto) * 1e9
    e, n = candele()
    print("candele", len(n), "riempimenti", int(n.sum()), flush=True)
    t0 = time.time()
    fatte = []
    for t in n.index:
        if sb.usati[0] > tetto:
            break
        g = mn.giorno_testo(int(t) // 288 + z.G0)
        a = (z.G0 * 288 + int(t)) * 300_000

        def fai(s):
            base = z.meta()[s]["base"]
            f = CART / f"{t}_{s}.npy"
            if f.exists():
                return
            x = sb.corrente(f"futures/um/daily/aggTrades/{base}/{base}-aggTrades-{g}.zip", [(a - 2000, a + 302_000)], 5, [1, 2, 6])
            if x is not None:
                x[:, 0] = (x[:, 0] - a) / 1000
                np.save(f, x)

        with ThreadPoolExecutor(6) as p:
            list(p.map(fai, e.s[e.t == t]))
        fatte.append(int(t))
        print(g, pd.Timestamp(a, unit="ms").strftime("%H:%M"), int(n[t]), round(sb.usati[0] / 1e9, 2), "GB", round(time.time() - t0), "s", flush=True)
    (CART / "fatte.json").write_text(json.dumps(fatte))


def tempi(v):
    """Secondo del riempimento (primo scambio di un venditore sotto il livello) per i riempimenti di v nelle candele lette; NaN dove non letto."""
    e = mn.unisci(v)
    fatte = {int(f.name.split("_")[0]) for f in CART.glob("*.npy")}
    sec = np.full(len(e), np.nan)
    usd = np.full(len(e), np.nan)
    for i, r in enumerate(e.itertuples()):
        if r.t in fatte:
            f = CART / f"{r.t}_{r.s}.npy"
            if f.exists():
                x = np.load(f)
                x = x[(x[:, 0] >= 0) & (x[:, 0] < 300)]
                k = np.flatnonzero((x[:, 1] < r.L) & (x[:, 3] == 1))
                if len(k):
                    sec[i] = x[k[0], 0]
                    usd[i] = float((x[k, 1] * x[k, 2]).sum())
    return e.assign(secondo=sec, usd_sotto=usd)


def conto_ritardo(e, rit, quota=0.10):
    """Il conto in cui gli altri ordini spariscono `rit` secondi dopo il riempimento che occupa il decimo posto. Secondi veri dove letti, altrove il minuto (riempimenti sparsi a caso nel minuto)."""
    g = e[e.me >= 0].copy()
    u = np.random.default_rng(348).random(len(g)) * 60
    g["ss"] = g.secondo.where(g.secondo.notna(), g.me * 60 + u)
    g["b0"], g["bx"] = g.be1.fillna(g.b0), g.bu1.fillna(g.bx)
    g["abs"] = g.t * 300.0 + g.ss
    g = g.sort_values("abs")
    # scelta di chi entra, in ordine di tempo
    aperte, fermo, tieni = [], {}, []
    for r in g.itertuples():
        if r.t <= fermo.get(r.s, -1):
            continue
        vive = [a for a in aperte if a[1] >= r.t]
        aperte = vive
        if sum(a[0] <= r.abs - rit for a in vive) >= 10:
            continue
        aperte.append((r.abs, r.u))
        fermo[r.s] = r.u + 288
        tieni.append(r.Index)
    h = g.loc[tieni].copy()
    h["sec"] = h.ss
    eq, d, s = z.conto(h, posti=10 ** 6, scelta="primo", quota=quota)
    return eq, d.merge(h[["s", "t", "ss"]], on=["s", "t"])


def dentro_il_giorno(eq, d, B1):
    """Peggior momento minuto per minuto (moneta al minimo, Bitcoin al massimo), leva e margine di mantenimento, per i giorni con più di 10 posizioni e i 15 giorni peggiori."""
    out = []
    for gg in sorted(set(d.t // 288) | set(d.u // 288)):
        su = d[(d.t // 288 <= gg) & (d.u // 288 >= gg)]
        a0 = int(gg) * 1440
        mi, ma, lo = np.zeros(1440), np.zeros(1440), np.zeros(1440)
        for o in su.itertuples():
            A = mn.minuti(o.s, int(gg) + z.G0)
            i0, i1 = max(o.t * 5 + int(o.ss // 60) - a0, 0), min(o.u * 5 + 4 - a0, 1439)
            sl = slice(i0, i1 + 1)
            cl = pd.Series(A[3]).ffill().bfill().to_numpy()[sl]
            l_ = pd.Series(A[2]).ffill().bfill().to_numpy()[sl]
            parte = 0.0
            if o.t // 288 < gg:
                parte = o.q * (z.prezzo(o.s, int(gg) * 288 - 1) - o.L) - o.qb * (z.prezzo("BTCUSDT", int(gg) * 288 - 1) - o.b0)
            b = B1[:, a0:a0 + 1440]
            mi[sl] += o.q * (np.minimum(l_, cl) - o.L) - o.qb * (b[1][sl] - o.b0) - parte
            if i1 < 1439:
                mi[i1 + 1:] += o.q * (o.px - o.L) - o.qb * (o.bx - o.b0) + o.spese - parte
            ma[sl] += o.q * cl * 0.05 + o.qb * b[3][sl] * 0.004
            lo[sl] += o.q * cl + o.qb * b[3][sl]
        W = eq[int(gg)] + mi
        out.append((mn.giorno_testo(int(gg) + z.G0), W.min() / eq[int(gg)] - 1, float((ma / np.maximum(W, 1e-9)).max()), float((lo / np.maximum(W, 1e-9)).max()), len(su)))
    return pd.DataFrame(out, columns=["giorno", "peggio", "mantenimento", "leva", "operazioni"])


def esito():
    out = {}
    B1 = np.load(z.CACHE / "btc1.npy")
    RIT = (0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 30, 60)
    for v in ("C", "A", "B"):
        e = tempi(v)
        lib = e.loc[liberi(v).index]
        righe = []
        for t, x in lib[lib.secondo.notna()].groupby("t"):
            x = x.sort_values("secondo").secondo.to_numpy()
            if len(x) < 10:
                continue
            k = x - x[9]
            righe.append(dict(candela=pd.Timestamp((z.G0 * 288 + int(t)) * 300, unit="s").strftime("%Y-%m-%d %H:%M"), riempimenti=len(x), dal_primo_al_decimo_s=round(float(x[9] - x[0]), 2),
                              **{f"entro_{r}s": int((k <= r).sum()) for r in RIT}))
        r = dict(candele=righe, letti=int(e.secondo.notna().sum()))
        print(v)
        print(pd.DataFrame(righe).to_string(), flush=True)
        for rit in (0, 0.1, 0.25, 0.5, 1, 2, 5, 60):
            eq, d = conto_ritardo(e, rit)
            P = dentro_il_giorno(eq, d, B1)
            k = np.zeros(z.N + 1)
            np.add.at(k, d.t.to_numpy(), 1)
            np.add.at(k, d.u.to_numpy() + 1, -1)
            w = P.nsmallest(3, "peggio")
            r[f"ritardo {rit} s"] = z.corta(z.settimane(eq), eq) | dict(n=len(d), posizioni_massime=int(np.cumsum(k).max()), peggior_momento=round(float(P.peggio.min()), 3), mantenimento_massimo=round(float(P.mantenimento.max()), 3),
                                                                        leva_massima=round(float(P.leva.max()), 1), giorni_peggiori=w.round(3).values.tolist())
            print(v, rit, r[f"ritardo {rit} s"], flush=True)
        out[v] = r
    z.scrivi("folla", out)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
