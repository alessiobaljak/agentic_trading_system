"""Prova 244: aste ufficiali del giorno di entrata e delle due uscite (60ª e 20ª seduta). Scelta del prezzo come scarica_aste.scegli (lo scambio d'asta più grande)."""
import threading
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from stock.ricerca.prova_244.casi import D, legame_pulito
from stock.ricerca.prova_244.scarica import a_pagine
from stock.ricerca.prova_244.universo import calendario
from stock.ricerca.scarica_aste import scegli


def main():
    U = pd.read_csv(D / "universo.csv", parse_dates=["entrata"]); cal = calendario().index[1:]
    nomi = set(zip(*(legame_pulito()[legame_pulito().tipo == "simbolo"][k] for k in ("cik", "serie"))))
    R = []
    for r in U.itertuples():
        for h in (0, 20, 60):
            if r.e + h < len(cal): R.append((r.serie, cal[r.e + h].strftime("%Y-%m-%d"), r.entrata.strftime("%Y-%m-%d") if (r.cik, r.serie) in nomi else ""))
    R = pd.DataFrame(R, columns=["serie", "g", "asof"]).drop_duplicates()

    def uno(t):
        (g, asof), y = t
        A = a_pagine("auctions", "auctions", sorted(y.serie.unique()), {"start": g, "end": g + "T23:59:00Z", **({"asof": asof} if asof else {})})
        return [(s, g, asof, *scegli(a.get("o"))[:1]) for s, L in A.items() for a in L if a["d"] == g]
    out = []
    with ThreadPoolExecutor(5) as ex:
        for n, z in enumerate(ex.map(uno, R.groupby(["g", "asof"]))):
            out += z
            if n % 300 == 0: print(n, flush=True)
    pd.DataFrame(out, columns=["serie", "g", "asof", "ap"]).to_parquet(D / "aste.parquet"); print("FINITO", len(out), "su", len(R))


if __name__ == "__main__":
    main()
