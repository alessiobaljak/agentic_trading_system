"""Prova 327: aste di chiusura dei giorni d'entrata e d'uscita (e di IWM). Solo GET, sotto le 20 richieste al minuto, niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_327.aste"""
import pandas as pd

from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_319.scarica import pagine
from stock.ricerca.prova_327.comune import D, carica
from stock.ricerca.prova_327.conto import piano


def chiusure(simboli, i, f):
    x = pagine("v2/stocks/auctions", simboli, "auctions", start=i, end=f + "T23:59:00Z")
    R = []
    for sim, L in x.items():
        for q in L:
            ch = scegli([z for z in (q.get("c") or []) if z["t"][:10] == q["d"]])[0]
            if ch: R.append((sim, q["d"], ch))
    return R


def main():
    G = carica(); K = G["K"]; e = piano(G)
    giorni = {}
    for r in e.itertuples():
        for t in (r.t_in, r.t_out):
            if t < len(K): giorni.setdefault(int(t), set()).add(r.simbolo)
    R = chiusure(["IWM"], "2016-01-01", "2024-12-31")
    print("giorni", len(giorni), flush=True)
    for i, (t, s) in enumerate(sorted(giorni.items())):
        g = str(K[t].date())
        R += chiusure(sorted(s), g, g)
        if i % 100 == 0: print(i, flush=True)
    pd.DataFrame(R, columns=["simbolo", "data", "asta"]).drop_duplicates(["simbolo", "data"]).to_parquet(D / "aste.parquet", index=False)
    print("FINE", len(R))


if __name__ == "__main__":
    main()
