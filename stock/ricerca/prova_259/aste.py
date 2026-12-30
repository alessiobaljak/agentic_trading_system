"""Prova 259: prezzo dell'asta di chiusura nei giorni di entrata e uscita, per i titoli dei due gruppi. Prima i file in casa, poi il resto
(una richiesta per giorno, meno di 60 al minuto, sola lettura) in dati/p259/aste.parquet. Uso: python3 -m stock.ricerca.prova_259.aste"""
import glob, time

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_259.prepara import D, DATI, QUI

CARTELLE = ("aste500", "aste500c", "aste1500", "aste1500c", "aste1500x")
FILE = D / "aste.parquet"


def servono():
    C = pd.read_csv(QUI / "calendario.csv", parse_dates=["entrata", "uscita"])
    G = pd.read_csv(QUI / "gruppi.csv", keep_default_na=False)
    x = G.merge(C[["mese", "entrata", "uscita"]], on="mese")
    return pd.concat([x[["sim", k]].rename(columns={k: "g"}) for k in ("entrata", "uscita")]).drop_duplicates()


def in_casa(n):
    R, giorni, sim = [], set(n.g), set(n.sim)
    for c in CARTELLE:
        for f in glob.glob(str(DATI / c / "*.parquet")):
            d = pd.read_parquet(f, columns=["sim", "g", "ch"])
            d["g"] = pd.to_datetime(d.g)
            R.append(d[d.g.isin(giorni) & d.sim.isin(sim)])
    d = pd.concat(R, ignore_index=True).dropna(subset=["ch"]).drop_duplicates(["sim", "g"], keep="last")
    return d.merge(n, on=["sim", "g"])


def chiedi(simboli, g):
    R, tok = [], None
    while True:
        par = dict(symbols=",".join(simboli), start=g, end=g + "T23:59:00Z", limit=10000, feed="sip")
        if tok:
            par["page_token"] = tok
        for k in range(6):
            time.sleep(1.15)
            r = requests.get("https://data.alpaca.markets/v2/stocks/auctions", params=par, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(10)
                continue
            break
        if r.status_code == 400 and "symbol" in r.text:
            x = r.json().get("message", "").split(":")[-1].strip()
            assert x in simboli, r.text[:200]
            simboli = [s for s in simboli if s != x]
            continue
        r.raise_for_status()
        j = r.json()
        for s, L in (j.get("auctions") or {}).items():
            for a in L:
                if a["d"] == g:
                    R.append((s, a["d"], scegli([y for y in (a.get("c") or []) if y["t"][:10] == a["d"]])[0]))
        tok = j.get("next_page_token")
        if not tok:
            return R


if __name__ == "__main__":
    n = servono()
    assert n.g.max() <= vault.FINE_SVILUPPO
    casa = in_casa(n)
    print("prezzi d'asta che servono", len(n), "già in casa", len(casa), flush=True)
    vecchi = pd.read_parquet(FILE) if FILE.exists() else casa
    fatti = pd.concat([casa, vecchi]).drop_duplicates(["sim", "g"])
    m = n.merge(fatti[["sim", "g"]], on=["sim", "g"], how="left", indicator=True)
    m = m[m._merge == "left_only"]
    R, t0, k = [], time.time(), 0
    for g, x in m.groupby("g"):
        R += chiedi(sorted(x.sim), g.strftime("%Y-%m-%d"))
        k += 1
        if k % 60 == 0:
            print("giorni", k, "di", m.g.nunique(), flush=True)
    d = pd.DataFrame(R, columns=["sim", "g", "ch"])
    d["g"] = pd.to_datetime(d.g)
    t = pd.concat([fatti, d.dropna()]).drop_duplicates(["sim", "g"]).merge(n, on=["sim", "g"])
    vault.controlla_serie(t.set_index("g").sort_index())
    t.to_parquet(FILE)
    print("giorni chiesti", k, "secondi", round(time.time() - t0), "| coperti", len(t), "su", len(n))
