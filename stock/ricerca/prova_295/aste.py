"""Prova 295: prezzi delle aste di chiusura nei giorni d'entrata e d'uscita (Alpaca, al massimo 15 richieste al minuto). Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_295.aste"""
import time
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_295 import dati as dt
from stock.ricerca.prova_295.conto import prepara


def main():
    M = prepara(aste=False)
    f = dt.D / "aste.csv"
    gia = pd.read_csv(f, keep_default_na=False) if f.exists() else pd.DataFrame(columns=["col", "g", "ch"])
    fatti = set(zip(gia.col, gia.g.astype(str)))
    voluti = {}
    for e in M["E"].itertuples():
        for i in (e.entrata, e.uscita):
            if 0 <= i < len(M["K"]) and e.apribile:
                g = str(M["K"][i].date())
                if (e.col, g) not in fatti:
                    voluti.setdefault(g, {})[M["sorgente"][M["cols"].get_loc(e.col)][i]] = e.col
    R = gia.to_dict("records"); t0 = 0.0; n = 0
    for g, d in sorted(voluti.items()):
        sim = {c.split("~")[0]: k for c, k in d.items()}
        time.sleep(max(0, t0 + 4.1 - time.time())); t0 = time.time()
        p = dict(symbols=",".join(sorted(sim)), start=g, end=g + "T23:59:00Z", limit=10000, feed="sip", asof=g)
        try:
            j = chiedi("v2/stocks/auctions", p)
        except RuntimeError as ex:
            print("errore", g, str(ex)[:80]); j = {}
        out = j.get("auctions") or {}
        for s, col in sim.items():
            ch = None
            for r in out.get(s, []):
                if r["d"] == g:
                    ch = scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]
            R.append(dict(col=col, g=g, ch=ch if ch else ""))
        n += 1
        if n % 100 == 0:
            pd.DataFrame(R).to_csv(f, index=False); print(n, len(voluti), flush=True)
    pd.DataFrame(R).to_csv(f, index=False); print("fatto", len(R))


if __name__ == "__main__":
    main()
