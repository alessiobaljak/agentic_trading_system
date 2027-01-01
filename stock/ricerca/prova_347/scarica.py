"""Prova 347: aste ufficiali e barre giornaliere grezze (per il minimo, regola 201) di Alpaca per le serie delle coppie con casi, 2016-2024.
Al massimo 28 richieste al minuto; un file per gruppo di titoli, si riprende. Solo letture."""
import json, time
from pathlib import Path
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli

P = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p347")


def pagine(percorso, par, chiave):
    tok = None
    while True:
        time.sleep(2.15)
        j = chiedi(percorso, dict(par, **({"page_token": tok} if tok else {})))
        yield j.get(chiave) or {}
        tok = j.get("next_page_token")
        if not tok:
            return


def simboli():
    o = pd.read_parquet(P / "giorni.parquet")
    S = json.loads((P / "societa.json").read_text())
    fin = {int(c) for c, v in S.items() if v["sic"] and 6000 <= int(v["sic"]) <= 6299 or v["fondo"]}
    seg = o[(o.z.abs() >= 2) & (o.e5.abs() >= 0.03) & ~o.madre.isin(fin) & ~o.figlia.isin(fin)]
    chiavi = seg[["madre", "figlia"]].drop_duplicates()
    x = o.merge(chiavi, on=["madre", "figlia"])
    return sorted({c.split("~")[0] for c in pd.concat([x.cm, x.cf])} | {"SPY"})


if __name__ == "__main__":
    S = simboli()
    (P / "aste").mkdir(exist_ok=True)
    (P / "barre").mkdir(exist_ok=True)
    base = dict(start="2016-01-01", end="2024-12-31T23:59:00Z", limit=10000, feed="sip")
    for k in range(0, len(S), 10):
        g = S[k:k + 10]
        a, b = P / "aste" / f"{g[0]}.parquet", P / "barre" / f"{g[0]}.parquet"
        if not a.exists():
            R = [(s, r["d"], scegli(r.get("o"))[0]) for j in pagine("v2/stocks/auctions", dict(base, symbols=",".join(g)), "auctions") for s, L in j.items() for r in L]
            pd.DataFrame(R, columns=["sim", "g", "ap"]).to_parquet(a)
        if not b.exists():
            R = [(s, r["t"][:10], r["o"], r["l"], r["c"]) for j in pagine("v2/stocks/bars", dict(base, symbols=",".join(g), timeframe="1Day", adjustment="raw"), "bars") for s, L in j.items() for r in L]
            pd.DataFrame(R, columns=["sim", "g", "o", "l", "c"]).to_parquet(b)
        print(k + len(g), "di", len(S), flush=True)
