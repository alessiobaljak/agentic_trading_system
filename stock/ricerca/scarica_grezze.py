"""Chiusure giornaliere NON aggiustate (servono per il fattore vero di dividendi e frazionamenti). Uso: python3 -m stock.ricerca.scarica_grezze <elenco> <inizio> <fine> <cartella in dati/>"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
D = Path(__file__).with_name("dati")


def main(elenco, i, f, cart, per=50):
    S = sorted(set(Path(elenco).read_text().split())); c = D / cart; c.mkdir(parents=True, exist_ok=True); t0 = time.time()
    def uno(k):
        dest = c / f"{k:03d}.parquet"
        if dest.exists(): return
        R, tok = [], None
        while True:
            p = dict(symbols=",".join(S[k * per:(k + 1) * per]), timeframe="1Day", start=i, end=f, limit=10000, adjustment="raw", feed="sip")
            if tok: p["page_token"] = tok
            j = chiedi("v2/stocks/bars", p)
            for s, L in (j.get("bars") or {}).items(): R += [(s, x["t"][:10], x["c"]) for x in L]
            tok = j.get("next_page_token")
            if not tok: break
        pd.DataFrame(R, columns=["simbolo", "ora", "Craw"]).to_parquet(dest)
    n = (len(S) + per - 1) // per
    with ThreadPoolExecutor(6) as ex:
        for k, _ in enumerate(ex.map(uno, range(n))):
            if k % 10 == 0: print(k, n, round(time.time() - t0), flush=True)
    print("fatto", round(time.time() - t0))


if __name__ == "__main__": main(*sys.argv[1:5])
