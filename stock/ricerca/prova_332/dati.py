"""Prova 332: scarico dei dati (cedole, elenco delle società di credito, due file di mancate consegne di fine 2015, IWM). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_332.dati cedole | credito | ftd | iwm"""
import io, sys, threading, time
from pathlib import Path
import pandas as pd, requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_332")
R = Path("/home/user/agentic_trading_system/stock/ricerca")
D = R / "dati" / "p332"
TMP = D / "tmp"
FINE = pd.Timestamp("2024-12-31")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
PASSO = 1.6                      # meno di 40 richieste al minuto
_ultima = [0.0]
_turno = threading.Lock()


def chiedi(via, par):
    for t in range(15):
        with _turno:                                 # il passo vale per tutti i fili insieme
            attesa = _ultima[0] + PASSO - time.time()
            if attesa > 0: time.sleep(attesa)
            _ultima[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/" + via, params=par, timeout=120)
        except requests.RequestException:
            time.sleep(5 * (t + 1)); continue
        if r.status_code == 429: print("429: aspetto", flush=True); time.sleep(20 * (t + 1)); continue
        if r.status_code >= 500: time.sleep(5 * (t + 1)); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError("Alpaca non risponde")


def cedole():
    L, tok, n = [], None, 0
    while True:
        p = dict(types="cash_dividend", start="2014-10-01", end="2025-06-30", limit=1000)      # date di lavorazione, con margine
        if tok: p["page_token"] = tok
        j = chiedi("v1/corporate-actions", p); n += 1
        L += (j.get("corporate_actions") or {}).get("cash_dividends", []); tok = j.get("next_page_token")
        if not tok: break
    d = pd.DataFrame(L)
    for c in ("ex_date", "record_date", "payable_date", "process_date"):
        d[c] = pd.to_datetime(d.get(c), errors="coerce")
    d = d[(d.ex_date <= FINE)]                                                                  # mai stacchi oltre il 31/12/2024
    d[["symbol", "cusip", "ex_date", "record_date", "payable_date", "rate", "special", "foreign"]].to_parquet(D / "cedole.parquet", index=False)
    g = d.groupby(d.ex_date.dt.year)
    print("richieste", n, "righe", len(d))
    print(pd.DataFrame(dict(righe=g.size(), senza_registrazione=g.record_date.apply(lambda x: int(x.isna().sum())), senza_pagamento=g.payable_date.apply(lambda x: int(x.isna().sum())))).to_string())


def sec(url):
    for t in range(6):
        time.sleep(2.0)
        r = requests.get(url, headers=UA, timeout=180)
        if r.status_code == 200: return r.content
        print("SEC", r.status_code, url, flush=True)
        if r.status_code == 404: return None
        time.sleep(600 if r.status_code in (403, 429) else 15)
    raise RuntimeError("SEC non risponde")


def credito():
    """Elenco annuale della SEC delle società di credito alle imprese (business development company)."""
    base = "https://www.sec.gov/files/investment/data/other/business-development-company-report/business-development-company-{}.csv"
    T = []
    for a in range(2014, 2025):
        c = sec(base.format(a))
        if c is None: continue
        d = pd.read_csv(io.BytesIO(c), encoding="latin-1", dtype=str)
        col = [x for x in d.columns if "cik" in x.lower()][0]
        nome = [x for x in d.columns if "name" in x.lower()][0]
        T.append(pd.DataFrame(dict(anno=a, cik=pd.to_numeric(d[col], errors="coerce"), nome=d[nome])).dropna(subset=["cik"]))
    t = pd.concat(T); t.to_csv(D / "credito_bdc.csv", index=False)
    print("anni", sorted(t.anno.unique().tolist()), "società", t.cik.nunique())


def ftd():
    """I due file di dicembre 2015 (servono a gennaio 2016), ridotti come la prova 280."""
    from stock.ricerca.prova_280.scarica import indirizzi, riduci
    U = indirizzi(); split = pd.DataFrame(dict(sim=[], g=pd.to_datetime([]), molt=[]))
    for k in ("201512a", "201512b"):
        a, c = riduci(k, sec(U[k]), split)
        a.to_parquet(D / f"a_{k}.parquet", index=False); c.to_parquet(D / f"c_{k}.parquet", index=False)
        print(k, len(a), len(c))


def iwm():
    r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/IWM", params=dict(period1=1448928000, period2=1735689599, interval="1d", events="div,splits"), headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
    r.raise_for_status(); j = r.json()["chart"]["result"][0]
    g = pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert("America/New_York").normalize().tz_localize(None)
    d = pd.DataFrame(dict(data=g, chiusura=j["indicators"]["quote"][0]["close"]))
    v = {pd.to_datetime(x["date"], unit="s", utc=True).tz_convert("America/New_York").normalize().tz_localize(None): x["amount"] for x in j["events"]["dividends"].values()}
    d["cedola"] = d.data.map(v).fillna(0.0); d = d[d.data <= FINE]
    d.to_csv(D / "iwm.csv", index=False)
    print("IWM", len(d), d.data.min().date(), d.data.max().date(), "cedole", int((d.cedola > 0).sum()), "frazionamenti", len(j["events"].get("splits", {})))


if __name__ == "__main__":
    TMP.mkdir(parents=True, exist_ok=True)
    globals()[sys.argv[1]]()
