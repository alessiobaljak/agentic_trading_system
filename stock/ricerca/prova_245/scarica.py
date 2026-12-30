"""Prova 245: barre di Alpaca (solo GET, al più 1 richiesta ogni 1,05 secondi), 2016-2024. Uso: python3 -m stock.ricerca.prova_245.scarica mensili|giornaliere"""
import sys, time
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.prova_245.comune import D, QUI

_ultima = [0.0]


def piano(percorso, par):
    time.sleep(max(0.0, _ultima[0] + 1.05 - time.time()))
    _ultima[0] = time.time()
    return chiedi(percorso, par)


def barre(simboli, tf, agg):
    righe, tok = [], None
    while True:
        p = dict(symbols=",".join(simboli), timeframe=tf, start="2016-01-01", end="2024-12-31T23:59:00Z", limit=10000, adjustment=agg, feed="sip")
        if tok: p["page_token"] = tok
        try:
            j = piano("v2/stocks/bars", p)
        except RuntimeError as e:
            if str(e).startswith("400") and not tok:
                if len(simboli) == 1: print("simbolo rifiutato", simboli[0]); return []
                m = len(simboli) // 2
                return barre(simboli[:m], tf, agg) + barre(simboli[m:], tf, agg)
            raise
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["o"], b["c"], b["v"], b.get("vw")) for b in bb]
        tok = j.get("next_page_token")
        if not tok: return righe


def scarica(simboli, tf, agg, cartella, gruppo):
    c = D / cartella; c.mkdir(parents=True, exist_ok=True); t0 = time.time()
    for n, i in enumerate(range(0, len(simboli), gruppo)):
        f = c / f"{n:03d}.parquet"
        if f.exists(): continue
        d = pd.DataFrame(barre(simboli[i:i + gruppo], tf, agg), columns=["s", "g", "o", "c", "v", "vw"])
        d["g"] = pd.to_datetime(d.g); d.to_parquet(f)
        if n % 10 == 0: print(cartella, n, len(simboli) // gruppo, round(time.time() - t0), flush=True)


def leggi(cartella):
    return pd.concat([pd.read_parquet(f) for f in sorted((D / cartella).glob("*.parquet"))], ignore_index=True)


if __name__ == "__main__":
    f = pd.read_csv(QUI / "fondi.csv", keep_default_na=False)
    S = sorted(f[~f.leva_o_inverso].simbolo)
    if sys.argv[1] == "mensili":
        scarica(S, "1Month", "raw", "mensili", 200)
    else:
        m = leggi("mensili"); m["d"] = m.v * m.vw
        x = m.groupby("s").d.max(); T = sorted(x[x >= 8e6].index)
        print("fondi con almeno un mese da 8 milioni di controvalore:", len(T), flush=True)
        scarica(T, "1Day", "raw", "raw", 50)
        scarica(T, "1Day", "all", "all", 50)
    print("fatto")
