"""Prova 227: aste di chiusura e barre giornaliere (grezze, corrette per frazionamenti, corrette tutte) dei membri, 2016-2024; operazioni societarie.
Il simbolo di chi è uscito dall'indice si legge con asof = giorno prima dell'uscita. Nessun rendimento.   python3 -m stock.ricerca.prova_227.scarica_prezzi"""
from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from stock.ricerca.prova_227 import comune as C
from stock.ricerca.scarica_opzioni import chiedi

DAL, AL = "2016-01-04", "2024-12-31"
CART = C.D / "prezzi"


def chiave(sim, asof):
    return f"{sim}@{asof}" if asof else sim


def pagine(percorso, par):
    tok = None
    while True:
        p = dict(par, limit=10000, feed="sip")
        if tok:
            p["page_token"] = tok
        j = chiedi(percorso, p)
        yield j
        tok = j.get("next_page_token")
        if not tok:
            break


def blocco(a):
    nome, simboli, asof = a
    f = CART / f"{nome}.parquet"
    if f.exists():
        return
    base = dict(symbols=",".join(simboli), start=DAL, end=AL + "T23:59:00Z")
    if asof:
        base["asof"] = asof
    R = {}
    for j in pagine("v2/stocks/auctions", base):
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                for k, campo, codici in (("ap", "o", ("O", "Q")), ("ch", "c", ("6", "M"))):
                    x = [z for z in (r.get(campo) or []) if z.get("p", 0) > 0 and z["t"][:10] == r["d"]]
                    y = [z for z in x if z.get("c") in codici] or x
                    if y:
                        R.setdefault((s, r["d"]), {})[k] = max(y, key=lambda z: z.get("s", 0))["p"]
    for adj in ("raw", "split", "all"):
        for j in pagine("v2/stocks/bars", dict(base, timeframe="1Day", adjustment=adj, end=AL)):
            for s, L in (j.get("bars") or {}).items():
                for r in L:
                    if r["v"] > 0:                                # le barre a volume zero si buttano (README)
                        R.setdefault((s, r["t"][:10]), {})[adj] = r["c"]
    d = pd.DataFrame([dict(sim=s, g=g, **v) for (s, g), v in R.items()], columns=["sim", "g", "ap", "ch", "raw", "split", "all"])
    d["g"] = pd.to_datetime(d.g); d = d[d.g <= AL]
    d["chiave"] = [chiave(s, asof) for s in d.sim]
    d.to_parquet(f)


def societarie():
    f = C.D / "societarie.json"
    if f.exists():
        return
    out, tok = {}, None
    while True:
        p = dict(types="spin_off,stock_merger,stock_and_cash_merger", start=DAL, end=AL, limit=1000)
        if tok:
            p["page_token"] = tok
        j = chiedi("v1/corporate-actions", p)
        for k, v in (j.get("corporate_actions") or {}).items():
            out.setdefault(k, []).extend(v)
        tok = j.get("next_page_token")
        if not tok:
            break
    f.write_text(json.dumps(out))


if __name__ == "__main__":
    CART.mkdir(parents=True, exist_ok=True)
    societarie()
    T = C.tavola()
    oggi = sorted(T.sim[T["asof"] == ""].unique())
    A = [(f"oggi_{i:02d}", oggi[i:i + 20], "") for i in range(0, len(oggi), 20)]
    A += [(f"asof_{d}", sorted(g.sim.unique()), d) for d, g in T[T["asof"] != ""].groupby("asof")]
    t0 = time.time()
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(blocco, A))
    print("blocchi", len(A), "file", len(list(CART.glob("*.parquet"))), "secondi", round(time.time() - t0))
