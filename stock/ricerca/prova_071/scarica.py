"""Prova 71: scarica da Yahoo (agente «Mozilla/5.0», al massimo 1 richiesta al secondo) il NAV (simbolo X<simbolo>X) e il prezzo dei fondi chiusi candidati.
Nessun rendimento calcolato qui. Riprende da dove si e' fermata (un file per simbolo in dati/p71/). Fino al 31/12/2024 (vault: period2 = 1735603200).
    python3 -m stock.ricerca.prova_071.scarica elenco     # candidati -> dati/p71/candidati.csv
    python3 -m stock.ricerca.prova_071.scarica nav        # un NAV per candidato -> dati/p71/nav_<simbolo>.csv (o 'assente' in stato.csv)
    python3 -m stock.ricerca.prova_071.scarica prezzi     # prezzi dei candidati con NAV >= 500 giorni, e di AGG
"""
from __future__ import annotations

import sys
import time

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

D = DATI / "p71"
ELENCO = DATI / "p64_elenco.csv"
URL = "https://query1.finance.yahoo.com/v8/finance/chart/{s}"
PAR = {"period1": 1420070400, "period2": 1735603200, "interval": "1d"}
RX = r"Fund|Trust|Income|Portfolio|Strategic"
MIN_NAV = 500
_ultima = [0.0]


def candidati() -> pd.DataFrame:
    f = D / "candidati.csv"
    if f.exists():
        return pd.read_csv(f, dtype=str, keep_default_na=False)
    e = pd.read_csv(ELENCO, dtype=str, keep_default_na=False)
    e = e[e["borsa"].isin(["NYSE", "NASDAQ", "AMEX"]) & e["nome"].str.contains(RX, case=False, regex=True)]
    # un simbolo con due stati (attivo e uscito) e' un simbolo riusato: una riga sola, stato 'entrambi'
    g = e.groupby("simbolo").agg(borsa=("borsa", "first"), nome=("nome", "first"), stato=("stato", lambda s: "entrambi" if s.nunique() > 1 else s.iloc[0])).reset_index()
    D.mkdir(exist_ok=True)
    g.to_csv(f, index=False)
    return g


def yahoo_simbolo(s: str) -> str:
    return s.replace(".", "-")


def chiedi(simbolo: str) -> tuple[pd.DataFrame | None, str]:
    attesa = 1.05 - (time.time() - _ultima[0])
    if attesa > 0:
        time.sleep(attesa)
    _ultima[0] = time.time()
    for prova in range(3):
        try:
            r = requests.get(URL.format(s=yahoo_simbolo(simbolo)), params=PAR, headers={"User-Agent": "Mozilla/5.0"}, timeout=40)
        except Exception as e:  # rete
            time.sleep(3); continue
        if r.status_code == 404:
            return None, "404"
        if r.status_code == 429:
            time.sleep(30); continue
        if r.status_code != 200:
            return None, f"http {r.status_code}"
        try:
            j = r.json()["chart"]["result"][0]
            ts = j.get("timestamp") or []
            if not ts:
                return None, "vuoto"
            q = j["indicators"]["quote"][0]
            off = j["meta"].get("gmtoffset", -18000)
            idx = pd.to_datetime(pd.Series(ts) + off, unit="s").dt.normalize()
            d = pd.DataFrame({"data": idx, "Open": q.get("open"), "High": q.get("high"), "Low": q.get("low"), "Close": q.get("close"), "Volume": q.get("volume")})
            ad = j["indicators"].get("adjclose")
            d["AdjClose"] = ad[0]["adjclose"] if ad else d["Close"]
            d = d.dropna(subset=["Close"]).drop_duplicates("data").set_index("data")
            return vault.taglia(d), j["meta"].get("instrumentType", "")
        except Exception as e:
            return None, f"lettura {e!r}"[:60]
    return None, "rete"


def _stato(simbolo: str, esito: str, righe: int = 0, tipo: str = "") -> None:
    f = D / "stato.csv"
    nuovo = not f.exists()
    with f.open("a", encoding="utf-8") as fh:
        if nuovo:
            fh.write("simbolo,tipo,esito,righe,tipo_yahoo\n")
        fh.write(f"{simbolo},nav,{esito},{righe},{tipo}\n" if True else "")


def nav() -> None:
    c = candidati()
    fatti = set()
    if (D / "stato.csv").exists():
        fatti = set(pd.read_csv(D / "stato.csv")["simbolo"])
    for i, s in enumerate(c["simbolo"]):
        if s in fatti:
            continue
        d, info = chiedi("X" + s + "X")
        if d is None:
            _stato(s, "assente:" + info)
        else:
            d.to_csv(D / f"nav_{s}.csv"); _stato(s, "ok", len(d), info)
        if i % 100 == 0:
            print(i, len(c), flush=True)


def prezzi() -> None:
    st = pd.read_csv(D / "stato.csv")
    buoni = st[(st["esito"] == "ok") & (st["righe"] >= MIN_NAV)]["simbolo"].tolist()
    for i, s in enumerate(buoni + ["AGG"]):
        f = D / f"prezzo_{s}.csv"
        if f.exists():
            continue
        d, info = chiedi(s)
        if d is None:
            (D / f"prezzo_{s}.assente").write_text(info)
        else:
            d.to_csv(f)
        if i % 50 == 0:
            print(i, len(buoni), flush=True)


if __name__ == "__main__":
    {"elenco": lambda: print(len(candidati())), "nav": nav, "prezzi": prezzi}[sys.argv[1]]()
