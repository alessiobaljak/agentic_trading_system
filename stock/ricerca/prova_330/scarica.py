"""Prova 330: barre giornaliere grezze (v, vw, n) e aste. Solo lettura, al massimo 39 richieste al minuto (1,55 s l'una), si può riprendere.
Uso: python3 -m stock.ricerca.prova_330.scarica barre|ripassa|aste"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_329.scarica import chiedi, conta
from stock.ricerca.scarica_aste import scegli

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p330")
FINE = "2024-12-31"


def pagine(percorso, par, chiave):
    tok = None
    while True:
        p = dict(par)
        if tok: p["page_token"] = tok
        j = chiedi(percorso, p); par["symbols"] = p["symbols"]
        yield from (j.get(chiave) or {}).items()
        tok = j.get("next_page_token")
        if not tok: return


def barre_di(sim, asof=None):
    par = dict(symbols=",".join(sim), timeframe="1Day", start="2016-01-01", end=FINE, limit=10000, adjustment="raw", feed="sip")
    if asof: par["asof"] = asof
    R = [(s, r["t"][:10], r["o"], r["c"], r["v"], r.get("vw") or r["c"], r.get("n") or 0) for s, L in pagine("bars", par, "bars") for r in L]
    d = pd.DataFrame(R, columns=["simbolo", "data", "o", "c", "v", "vw", "n"]); d["data"] = pd.to_datetime(d.data)
    return d.astype({"o": "float32", "c": "float32", "v": "float64", "vw": "float32", "n": "int32"})


def barre(passo=60):
    (D / "barre").mkdir(parents=True, exist_ok=True)
    S = sorted(pd.read_parquet(D / "universo.parquet", columns=["simbolo"]).simbolo.unique())
    for k in range(0, len(S), passo):
        f = D / "barre" / f"{k:05d}.parquet"
        if f.exists(): continue
        barre_di(S[k:k + passo]).to_parquet(f, index=False, compression="zstd")
        if k % 600 == 0: print(k, len(S), "richieste", conta["richieste"], flush=True)
    print("BARRE FATTE richieste", conta["richieste"], "rifiutati", sorted(set(conta["simboli_rifiutati"])), flush=True)


def ripassa():
    """Le serie i cui giorni non tornano con barre_tutte si richiedono con asof alla fine della serie."""
    from stock.ricerca.prova_330.grandezza import unisci
    x = unisci(solo_prima=True)
    m = x[~x.torna].groupby(["col", "simbolo"]).agg(n=("data", "size"), fine=("data", "max")).reset_index()
    m = m[m.n >= 20]; print("serie da ripassare", len(m), flush=True)
    (D / "ripasso").mkdir(exist_ok=True)
    m["asof"] = m.fine.dt.strftime("%Y-%m-%d"); m["anno"] = m.fine.dt.to_period("Q")
    k = 0
    for _, y in m.groupby("anno"):
        f = D / "ripasso" / f"{k:04d}.parquet"; k += 1
        if f.exists(): continue
        S = sorted(y.simbolo.unique())
        barre_di(S, y["asof"].max()).to_parquet(f, index=False, compression="zstd")
    print("RIPASSO FATTO richieste", conta["richieste"], flush=True)


def aste(passo=350):
    (D / "aste").mkdir(parents=True, exist_ok=True)
    q = pd.read_parquet(D / "servono.parquet")                     # data del segnale, simbolo
    g = pd.read_parquet(D / "m_c_a.parquet", columns=[]).index
    for mese, x in q.groupby(q.data.dt.to_period("M")):
        f = D / "aste" / f"{mese}.parquet"
        if f.exists(): continue
        S = sorted(x.simbolo.unique()); ult = min(g.searchsorted(x.data.max()) + 6, len(g) - 1)
        R = []
        for k in range(0, len(S), passo):
            par = dict(symbols=",".join(S[k:k + passo]), start=str(x.data.min().date()), end=str(g[ult].date()) + "T23:59:00Z", limit=10000, feed="sip")
            for s, L in pagine("auctions", par, "auctions"):
                for r in L: R.append((s, r["d"], scegli(r.get("o"))[0], scegli([z for z in (r.get("c") or []) if z["t"][:10] == r["d"]])[0]))
        d = pd.DataFrame(R, columns=["simbolo", "data", "ap", "ch"]); d["data"] = pd.to_datetime(d.data)
        d.astype({"ap": "float32", "ch": "float32"}).to_parquet(f, index=False, compression="zstd")
        if mese.month == 1: print(mese, "richieste", conta["richieste"], flush=True)
    print("ASTE FATTE richieste", conta["richieste"], flush=True)


if __name__ == "__main__":
    {"barre": barre, "ripassa": ripassa, "aste": aste}[sys.argv[1]]()
