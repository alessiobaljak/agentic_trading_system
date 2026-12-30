"""Prezzi Alpaca che servono al segnale e agli ordini: barra al minuto delle 15:45 del giorno del segnale, aste di chiusura dei giorni di cambio,
chiusure grezze e aggiustate per i soli frazionamenti alle fine trimestre (versione C)."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/prova_230")
from comune import *
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli
from universo import calendario, segnali

MEZZE = {"2019-11-29", "2024-11-29"}            # ultime sedute di mese con chiusura alle 13:00

def pagine(percorso, par, chiave):
    tok = None; fuori = {}
    while True:
        j = chiedi(percorso, dict(par, **({"page_token": tok} if tok else {})))
        for s, L in (j.get(chiave) or {}).items(): fuori.setdefault(s, []).extend(L)
        tok = j.get("next_page_token")
        if not tok: return fuori

def gruppi(x, n=100): return [x[k:k + n] for k in range(0, len(x), n)]

def alle1545(a):
    s, sim = a; ora = "12" if f"{s:%Y-%m-%d}" in MEZZE else "15"
    z = lambda m: pd.Timestamp(f"{s:%Y-%m-%d} {ora}:{m}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    r = pagine("v2/stocks/bars", dict(symbols=",".join(sim), timeframe="1Min", start=z("15"), end=z("44"), limit=10000, adjustment="raw", feed="sip", asof=f"{s.year}-12-31"), "bars")
    return [(s, k, L[-1]["c"], L[-1]["t"]) for k, L in r.items() if L]

def aste(a):
    s, d, sim = a
    r = pagine("v2/stocks/auctions", dict(symbols=",".join(sim), start=f"{d:%Y-%m-%d}", end=f"{d:%Y-%m-%d}T23:59:00Z", limit=10000, feed="sip", asof=f"{s.year}-12-31"), "auctions")
    return [(s, d, k, scegli([x for q in L for x in (q.get("c") or []) if x["t"][:10] == q["d"]])[0]) for k, L in r.items()]

def trimestre(a):
    y, q, sim, agg = a
    r = pagine("v2/stocks/bars", dict(symbols=",".join(sim), timeframe="1Day", start=f"{q - pd.Timedelta(days=6):%Y-%m-%d}", end=f"{q:%Y-%m-%d}", limit=10000, adjustment=agg, feed="sip", asof=f"{y}-12-31"), "bars")
    out = []
    for k, L in r.items():
        L = [b for b in L if b["v"] > 0]
        if L: out.append((y, q, k, agg, L[-1]["c"]))
    return out

def main():
    U = pd.read_parquet(DATI / "universo.parquet"); G = calendario(); S = segnali(G)
    A = [(s, g) for s in S for g in gruppi(sorted(U[U.s == s].sim))]
    with ThreadPoolExecutor(4) as ex: R = [r for L in ex.map(alle1545, A) for r in L]
    pd.DataFrame(R, columns=["s", "sim", "p", "t"]).to_parquet(DATI / "p1545.parquet", index=False); print("15:45 righe", len(R), flush=True)
    A = []
    for n, s in enumerate(S):
        d = [G[G.get_loc(s) + 1]] + ([G[G.get_loc(S[n + 1]) + 1]] if n + 1 < len(S) else [])
        A += [(s, x, g) for x in d for g in gruppi(sorted(U[U.s == s].sim))]
    with ThreadPoolExecutor(4) as ex: R = [r for L in ex.map(aste, A) for r in L]
    pd.DataFrame(R, columns=["s", "d", "sim", "asta"]).to_parquet(DATI / "aste.parquet", index=False); print("aste righe", len(R), flush=True)
    serve = {}
    for s in S:
        q = s + pd.offsets.QuarterEnd(0); q = q if q <= s else q - pd.offsets.QuarterEnd(1)
        for k in range(4): serve.setdefault((s.year, q - pd.offsets.QuarterEnd(k)), set()).update(U[U.s == s].sim)
    A = [(y, q, g, agg) for (y, q), x in serve.items() if q >= pd.Timestamp("2016-01-01") for g in gruppi(sorted(x)) for agg in ("raw", "split")]
    with ThreadPoolExecutor(4) as ex: R = [r for L in ex.map(trimestre, A) for r in L]
    pd.DataFrame(R, columns=["anno", "q", "sim", "agg", "c"]).to_parquet(DATI / "trimestri.parquet", index=False); print("trimestri righe", len(R))

if __name__ == "__main__":
    main()
