"""Il prezzo usato è della società di allora? Per ogni evento si chiede ad Alpaca la chiusura grezza di P-1 con asof = metà del trimestre
(il simbolo di allora) e la si confronta con quella del file. Solo un controllo da riportare: non toglie nulla. Nessun rendimento.
    python3 -m stock.ricerca.prova_159.controllo_simboli
"""
from __future__ import annotations
import time
import requests
import pandas as pd
from stock.ricerca.prova_159 import eventi as E


def barre(simboli, inizio, fine, asof):
    out, pagina = {}, None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Day", "start": inizio, "end": fine, "adjustment": "raw", "feed": "sip",
               "asof": asof, "limit": 10000}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=30)
        if r.status_code == 429:
            time.sleep(3)
            continue
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            out.setdefault(s, {}).update({b["t"][:10]: b["c"] for b in bb})
        pagina = j.get("next_page_token")
        if not pagina:
            return out
        time.sleep(0.3)


def main():
    s, cal, div, u, rend, C, ev, tolti = E.prepara_puliti()
    raw = E.pannello("p20_raw_universo.csv.gz", cal)
    t = pd.concat([ev[5].assign(v1=True), ev[2].assign(v1=False)]).drop_duplicates(["simbolo", "i"])
    t["giorno"] = cal[t.i.to_numpy() - 1]
    righe = []
    for q, g in t.groupby(t.giorno.dt.to_period("Q")):
        b = barre(sorted(g.simbolo.unique()), str(g.giorno.min().date()), str(g.giorno.max().date()), str((q.start_time + pd.Timedelta(days=45)).date()))
        for r in g.itertuples():
            a, f = b.get(r.simbolo, {}).get(str(r.giorno.date())), raw.at[r.giorno, r.simbolo]
            if a is None or abs(a / f - 1) > 0.02:
                righe.append({"simbolo": r.simbolo, "P": str(r.P.date()), "chiusura_asof": a, "chiusura_file": f, "in_V1": r.v1})
    d = pd.DataFrame(righe, columns=["simbolo", "P", "chiusura_asof", "chiusura_file", "in_V1"])
    d.to_csv(E.QUI / "risultati" / "simboli_diversi.csv", index=False)
    print("eventi controllati", len(t), "diversi o assenti", len(d), "di cui V1", int(d.in_V1.sum()) if len(d) else 0)
    if len(d):
        print(d.groupby("simbolo").agg(n=("P", "size"), da=("P", "min"), a=("P", "max"), v1=("in_V1", "sum"), asof=("chiusura_asof", "first"),
                                       file=("chiusura_file", "first")).to_string())


if __name__ == "__main__":
    main()
