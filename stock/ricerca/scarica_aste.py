"""Prezzi UFFICIALI delle aste d'apertura e di chiusura (Alpaca, /v2/stocks/auctions): lo scambio più grande con codice O/Q (apertura) e 6/M (chiusura).
Il prezzo d'apertura delle barre giornaliere è invece il primo scambio di qualunque borsa, a volte di una sola azione.
Uso: python3 -m stock.ricerca.scarica_aste <file con un simbolo per riga> 2016-01-01 2024-12-31 <cartella in dati/>"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
DATI = Path(__file__).with_name("dati")


def scegli(L):
    L = [x for x in (L or []) if x.get("p", 0) > 0]
    if not L: return (None, None, None)
    x = max(L, key=lambda z: z.get("s", 0)); return x["p"], x.get("s", 0), x["x"]


def blocco(a):
    sim, i, f, dest = a
    if dest.exists(): return 0
    R, tok, n = [], None, 0
    while True:
        p = dict(symbols=",".join(sim), start=i, end=f + "T23:59:00Z", limit=10000, feed="sip")
        if tok: p["page_token"] = tok
        j = chiedi("v2/stocks/auctions", p); n += 1
        for s, L in (j.get("auctions") or {}).items():
            for r in L: R.append((s, r["d"], *scegli(r.get("o")), *scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])))
        tok = j.get("next_page_token")
        if not tok: break
    d = pd.DataFrame(R, columns=["sim", "g", "ap", "ap_n", "ap_x", "ch", "ch_n", "ch_x"]); d["g"] = pd.to_datetime(d["g"]); d.to_parquet(dest); return n


def main(fs, i, f, cart, per=20, lav=5):
    c = DATI / cart; c.mkdir(parents=True, exist_ok=True); S = sorted(set(Path(fs).read_text().split())); t0 = time.time()
    A = [(S[k:k + per], i, f, c / f"{i}_{f}_{S[k]}_{len(S[k:k + per])}.parquet") for k in range(0, len(S), per)]; tot = 0
    with ThreadPoolExecutor(lav) as ex:
        for n, p in enumerate(ex.map(blocco, A)):
            tot += p
            if n % 5 == 0: print(n + 1, len(A), "pagine", tot, "secondi", round(time.time() - t0), flush=True)
    print("fatto", tot, round(time.time() - t0))


if __name__ == "__main__":
    main(*sys.argv[1:5])
