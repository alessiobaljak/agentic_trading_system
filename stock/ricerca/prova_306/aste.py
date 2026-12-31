"""Prova 306: aste di chiusura ufficiali nei nove giorni di formazione (banche dell'universo e KRE). Una richiesta ogni 5 secondi (12 al minuto).
Scrive ricerca/dati/p306/aste.parquet. Uso: python3 -m stock.ricerca.prova_306.aste"""
import time
from pathlib import Path
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_306")
DEST = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p306/aste.parquet")


def blocco(sim, g):
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(sim), start=g, end=g + "T23:59:00Z", limit=10000, feed="sip")
        if tok:
            p["page_token"] = tok
        time.sleep(5)
        j = chiedi("v2/stocks/auctions", p)
        for s, L in (j.get("auctions") or {}).items():
            R += [(s, r["d"], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]) for r in L]
        tok = j.get("next_page_token")
        if not tok:
            return R


if __name__ == "__main__":
    U = pd.read_csv(QUI / "conteggio_banche.csv")
    R = []
    for g, x in U.groupby("formazione"):
        S = sorted(set(x.simbolo)) + ["KRE"]
        for k in range(0, len(S), 100):
            R += blocco(S[k:k + 100], g)
    d = pd.DataFrame(R, columns=["sim", "g", "asta"])
    d.to_parquet(DEST, index=False)
    print("aste", len(d), "con prezzo", int(d.asta.notna().sum()))
