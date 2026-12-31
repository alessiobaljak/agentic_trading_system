"""Prova 303: scarico dei dati fino al 31 dicembre 2024. Yahoo (rendimenti con dividendi), Alpaca (chiusure non corrette, correzione totale per controllo,
aste di chiusura di 50 sedute a caso, seme 303). Alpaca al massimo 14 richieste al minuto. Solo lettura."""
import time
from pathlib import Path
import numpy as np
import pandas as pd
import requests
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli

D = Path(__file__).resolve().parents[1] / "dati" / "p303"
SIM = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "SPY"]
FINE = pd.Timestamp("2024-12-31")


def yahoo(s):
    par = dict(period1=int(pd.Timestamp("2015-01-01", tz="UTC").timestamp()), period2=int(pd.Timestamp("2025-01-01", tz="UTC").timestamp()),
               interval="1d", events="div,split")
    for k in range(6):
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}", params=par, headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
        if r.status_code == 200: break
        time.sleep(5 + 5 * k)
    r.raise_for_status(); j = r.json()["chart"]["result"][0]
    giorni = lambda t: pd.to_datetime(t, unit="s", utc=True).tz_convert("America/New_York").normalize().tz_localize(None)
    d = pd.DataFrame({"sim": s, "g": giorni(j["timestamp"]), "close": j["indicators"]["quote"][0]["close"], "adj": j["indicators"]["adjclose"][0]["adjclose"]})
    ev = [(s, giorni([v["date"]])[0], tipo, v.get("amount") if tipo == "dividends" else v["numerator"] / v["denominator"])
          for tipo, m in (j.get("events") or {}).items() for v in m.values()]
    return d, ev


def lente(percorso, par):
    time.sleep(4.3); return chiedi(percorso, par)


def barre(correzione):
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(SIM), timeframe="1Day", start="2016-01-01", end="2024-12-31T23:59:00Z", limit=10000, adjustment=correzione, feed="sip")
        if tok: p["page_token"] = tok
        j = lente("v2/stocks/bars", p)
        R += [(s, r["t"][:10], r["c"], r["v"]) for s, L in (j.get("bars") or {}).items() for r in L]
        tok = j.get("next_page_token")
        if not tok: break
    d = pd.DataFrame(R, columns=["sim", "g", "c", "v"]); d["g"] = pd.to_datetime(d.g); return d


def main():
    D.mkdir(parents=True, exist_ok=True)
    tutte, eventi = [], []
    for s in SIM:
        d, ev = yahoo(s); tutte.append(d); eventi += ev; time.sleep(1.5)
    y = pd.concat(tutte); assert y.g.max() <= FINE
    y.to_parquet(D / "yahoo.parquet"); pd.DataFrame(eventi, columns=["sim", "g", "tipo", "valore"]).to_parquet(D / "eventi.parquet")
    g, a = barre("raw"), barre("all"); assert g.g.max() <= FINE and a.g.max() <= FINE
    g.to_parquet(D / "alpaca_grezze.parquet"); a.to_parquet(D / "alpaca_corrette.parquet")
    sedute = pd.DatetimeIndex(sorted(y[(y.sim == "SPY") & (y.g >= "2016-01-05")].g.unique()))
    scelte = sorted(np.random.default_rng(303).choice(len(sedute), 50, replace=False))
    R = []
    for i in scelte:
        for gg in (sedute[i - 1] if i > 0 else sedute[0], sedute[i]):
            j = lente("v2/stocks/auctions", dict(symbols=",".join(SIM), start=str(gg.date()), end=str(gg.date()) + "T23:59:00Z", limit=10000, feed="sip"))
            for s, L in (j.get("auctions") or {}).items():
                for r in L: R.append((s, gg, sedute[i], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
    pd.DataFrame(R, columns=["sim", "g", "scelta", "ch"]).to_parquet(D / "aste50.parquet")
    print("yahoo", len(y), "alpaca", len(g), len(a), "aste", len(R), "eventi", len(eventi))


if __name__ == "__main__":
    main()
