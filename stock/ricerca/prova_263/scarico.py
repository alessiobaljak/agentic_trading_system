"""Prova 263, dati mancanti. Sola lettura da Alpaca, al massimo 40 richieste al minuto. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_263.scarico nomi | mensili | giornalieri SIM1,SIM2,..."""
import glob, os, re, sys, time
from pathlib import Path
import pandas as pd
import requests
from stock.ricerca.simboli import simboli_noti

DATI = Path(__file__).resolve().parents[1] / "dati"; D = DATI / "p263"; FINE = "2024-12-31"
_ultima = [0.0]


def chiedi(url, par):
    for tentativo in range(8):
        time.sleep(max(0, 1.5 - (time.time() - _ultima[0]))); _ultima[0] = time.time()
        r = requests.get(url, params=par, timeout=90)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10); continue
        return r
    r.raise_for_status()


def nomi():
    R = []
    for stato in ("active", "inactive"):
        r = chiedi("https://paper-api.alpaca.markets/v2/assets", {"status": stato, "asset_class": "us_equity"}); r.raise_for_status()
        R += [{"simbolo": a["symbol"], "borsa": a.get("exchange"), "stato": stato, "nome": a.get("name", "")} for a in r.json()]
    pd.DataFrame(R).to_csv(D / "nomi.csv", index=False); print("nomi", len(R))


def barre(simboli, intervallo, aggiustamento):
    R, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": intervallo, "start": "2016-01-01", "end": FINE, "limit": 10000, "adjustment": aggiustamento, "feed": "sip"}
        if pagina: par["page_token"] = pagina
        r = chiedi("https://data.alpaca.markets/v2/stocks/bars", par)
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1: return []
            m = len(simboli) // 2
            return barre(simboli[:m], intervallo, aggiustamento) + barre(simboli[m:], intervallo, aggiustamento)
        r.raise_for_status(); j = r.json()
        for s, L in (j.get("bars") or {}).items():
            R += [(s, b["t"][:10], b["o"], b["c"], b["v"], b.get("vw")) for b in L]
        pagina = j.get("next_page_token")
        if not pagina: return R


def tavola(R):
    d = pd.DataFrame(R, columns=["simbolo", "data", "o", "c", "v", "vw"]); d["data"] = pd.to_datetime(d.data)
    return d[d.data <= pd.Timestamp(FINE)]


def coperti():
    P = set(pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo"]).simbolo)
    F = {re.match(r"alpaca_(.+?)_1Day_", os.path.basename(f)).group(1) for f in glob.glob(str(DATI / "alpaca_*_1Day_2015-01-01_2024-12-31_raw.csv.gz"))}
    return P, F


def mensili():
    P, F = coperti(); S = sorted(set(simboli_noti()) - P - F); R = []
    for i in range(0, len(S), 100):
        R += barre(S[i:i + 100], "1Month", "raw")
        if i % 2000 == 0: print(i, len(S), len(R), flush=True)
    tavola(R).to_parquet(D / "mensili_scoperti.parquet", index=False); print("simboli chiesti", len(S), "righe", len(R))


def giornalieri(simboli):
    for agg in ("raw", "all"):
        R = []
        for i in range(0, len(simboli), 40): R += barre(simboli[i:i + 40], "1Day", agg)
        tavola(R).to_parquet(D / f"giornalieri_{agg}.parquet", index=False); print(agg, len(R))


if __name__ == "__main__":
    D.mkdir(exist_ok=True)
    if sys.argv[1] == "giornalieri": giornalieri(sys.argv[2].split(","))
    else: {"nomi": nomi, "mensili": mensili}[sys.argv[1]]()
