"""Prova 293: le barre giornaliere delle società del legame che barre_complete.parquet non ha. Solo lettura, fino al 31/12/2024,
al massimo 15 richieste al minuto. Uso: python3 -m stock.ricerca.prova_293.scarica_barre  ->  dati/p293/barre_mancanti.parquet"""
import time
from pathlib import Path
import pandas as pd
import requests

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p293")
URL = "https://data.alpaca.markets/v2/stocks/"
# simbolo: giorno in cui era in uso (parametro asof)
MANCANO = {"OPRT": "2024-12-31", "RM": "2024-12-31", "FPAY": "2024-12-31", "HMPT": "2023-06-30", "GHLD": "2024-12-31", "WAC": "2017-12-29",
           "DHCP": "2018-12-31", "CPSS": "2024-12-31", "TFSL": "2024-12-31", "SBT": "2024-06-28", "SGM": "2017-03-31", "TCB": "2019-06-28",
           "BXS": "2021-10-01", "ELVT": "2022-12-30", "IMH": "2023-12-29", "JGW": "2017-06-30", "LINC": "2024-12-31", "NICK": "2023-12-29",
           "ASFI": "2020-01-31", "BMTX": "2024-12-31"}


def chiedi(percorso, par):
    for k in range(8):
        time.sleep(4.5)
        r = requests.get(URL + percorso, params=par, timeout=90)
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10 * (k + 1)); continue
        raise ValueError(f"{r.status_code} {r.text[:120]}")
    raise RuntimeError("troppi tentativi")


def serie(s, asof, adj):
    R, tok = [], None
    while True:
        p = dict(symbols=s, timeframe="1Day", start="2016-01-01", end="2024-12-31", limit=10000, adjustment=adj, feed="sip", asof=asof)
        if tok:
            p["page_token"] = tok
        j = chiedi("bars", p)
        R += (j.get("bars") or {}).get(s, [])
        tok = j.get("next_page_token")
        if not tok:
            return pd.DataFrame(R)


def main():
    DATI.mkdir(parents=True, exist_ok=True)
    out = []
    for s, asof in MANCANO.items():
        a, r = serie(s, asof, "all"), serie(s, asof, "raw")
        if a.empty or r.empty:
            print(s, "nessuna barra"); continue
        a["data"] = pd.to_datetime(a.t.str[:10]); r["data"] = pd.to_datetime(r.t.str[:10])
        x = a[["data", "o", "c"]].merge(r[["data", "c", "v", "vw"]], on="data", suffixes=("", "_r"))
        x = x[x.v > 0]
        out.append(pd.DataFrame(dict(col=s + "~p293", simbolo=s, data=x.data, o_a=x.o, c_a=x.c, c_r=x.c_r, dollari=x.v * x.vw)))
        print(s, len(x), x.data.min().date(), x.data.max().date(), round(float((x.v * x.vw).median()) / 1e6, 1), "M", flush=True)
    d = pd.concat(out, ignore_index=True)
    assert d.data.max() <= pd.Timestamp("2024-12-31")
    d.to_parquet(DATI / "barre_mancanti.parquet", index=False)


if __name__ == "__main__":
    main()
