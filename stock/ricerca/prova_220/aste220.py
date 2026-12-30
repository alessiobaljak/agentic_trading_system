"""Prova 220: prezzi ufficiali dell'asta di chiusura (Alpaca, /v2/stocks/auctions) di ogni serie usata, 2016-2024.
Uso: python3 -m stock.ricerca.prova_220.aste220"""
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.prova_220.eventi import D, QUI, chiedi
from stock.ricerca.scarica_aste import scegli     # codice riusato: lo scambio più grande dell'asta


def una(s, asof, da):
    par = dict(symbols=s, start=da, end="2024-12-31T23:59:00Z", limit=10000, feed="sip")
    if asof: par["asof"] = asof
    R = []
    while True:
        j = chiedi("auctions", par)
        for r in (j.get("auctions") or {}).get(s, []):
            R.append((r["d"], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
        if not j.get("next_page_token"): return R
        par = dict(par, page_token=j["next_page_token"])


if __name__ == "__main__":
    e = pd.read_csv(QUI / "eventi.csv"); chiavi = ["SPY@"] + sorted(set(e[e.stato == "ok"].chiave)); out = []
    for k, ch in enumerate(chiavi):
        s, asof = ch.split("@"); out += [(ch, d, p) for d, p in una(s, asof, "2016-01-01") if p]
        if k % 100 == 0: print("aste", k, len(chiavi), flush=True)
    d = pd.DataFrame(out, columns=["chiave", "data", "ch"]); d["data"] = pd.to_datetime(d.data); d = d[d.data <= vault.FINE_SVILUPPO]
    d.to_parquet(D / "aste.parquet"); print("FINITO serie", d.chiave.nunique(), "di", len(chiavi), "righe", len(d))
