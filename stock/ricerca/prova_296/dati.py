"""Prova 296: scarico dei dati (cedole, operazioni societarie, moduli dei fondi, aste). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_296.dati cedole | societarie | fondi | casi | aste"""
import gzip, json, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_296")
R = Path("/home/user/agentic_trading_system/stock/ricerca")
D = R / "dati" / "p296"
FINE = pd.Timestamp("2024-12-31")
BASE = "https://data.alpaca.markets/"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
PASSO = 1.6                      # meno di 40 richieste al minuto
_ultima = [0.0]


def chiedi(via, par):
    for t in range(12):
        attesa = _ultima[0] + PASSO - time.time()
        if attesa > 0: time.sleep(attesa)
        _ultima[0] = time.time()
        try:
            r = requests.get(BASE + via, params=par, timeout=120)
        except requests.RequestException:
            time.sleep(5 * (t + 1)); continue
        if r.status_code == 429: print("429: aspetto", flush=True); time.sleep(20 * (t + 1)); continue
        if r.status_code >= 500: time.sleep(5 * (t + 1)); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError("Alpaca non risponde")


def azioni_societarie(tipi, da, a):
    out, tok = {}, None
    while True:
        p = dict(types=tipi, start=da, end=a, limit=1000)
        if tok: p["page_token"] = tok
        j = chiedi("v1/corporate-actions", p)
        for k, v in (j.get("corporate_actions") or {}).items(): out.setdefault(k, []).extend(v)
        tok = j.get("next_page_token")
        if not tok: return out


def cedole():
    j = azioni_societarie("cash_dividend", "2016-01-01", "2025-06-30")        # data di lavorazione, con margine
    d = pd.DataFrame(j["cash_dividends"]); d["ex_date"] = pd.to_datetime(d.ex_date)
    d = d[(d.ex_date >= "2016-01-01") & (d.ex_date <= FINE)]                  # mai oltre il 31/12/2024
    d[["symbol", "cusip", "ex_date", "rate", "special", "foreign"]].to_parquet(D / "cedole.parquet", index=False)
    print("cedole", len(d), d.ex_date.min().date(), d.ex_date.max().date(), "special", int(d.special.sum()), "foreign", int(d.foreign.sum()))


def societarie():
    R_ = []
    j = azioni_societarie("forward_split,reverse_split,unit_split,spin_off,stock_dividend", "2016-01-01", "2025-06-30")
    for tipo, L in j.items():
        for a in L:
            g = a.get("ex_date") or a.get("effective_date") or a.get("process_date")
            if g and g <= "2024-12-31":
                for c in ("symbol", "source_symbol", "old_symbol", "new_symbol"):
                    if a.get(c): R_.append((tipo, a[c], g))
    pd.DataFrame(R_, columns=["tipo", "symbol", "g"]).drop_duplicates().to_csv(D / "operazioni.csv", index=False)
    # cambi di simbolo: solo per riconoscere la serie (le serie portano il simbolo di oggi), nessun prezzo
    j = azioni_societarie("name_change", "2016-01-01", "2026-12-30")
    n = pd.DataFrame(j["name_changes"])
    n[[c for c in ("old_symbol", "new_symbol", "old_cusip", "new_cusip", "process_date") if c in n]].to_csv(D / "cambi_simbolo.csv", index=False)
    print("operazioni", len(R_), {k: len(v) for k, v in j.items()})


FORME = ("N-CSR", "N-CSRS", "N-CEN", "N-Q", "NPORT-P")


def fondi():
    """Società che depositano moduli da fondo (indice trimestrale della SEC), 2016-2024."""
    ciks = {}
    for anno in range(2016, 2025):
        for q in range(1, 5):
            for t in range(5):
                time.sleep(2.0)
                r = requests.get(f"https://www.sec.gov/Archives/edgar/full-index/{anno}/QTR{q}/form.gz", headers=UA, timeout=180)
                if r.status_code == 200: break
                print("SEC", r.status_code, flush=True); time.sleep(10 * (t + 1))
            else: raise RuntimeError("SEC non risponde")
            for riga in gzip.decompress(r.content).decode("latin-1").splitlines():
                p = riga.split()
                if p and p[0] in FORME:
                    m = re.search(r"(\d+)\s+\d{4}-\d\d-\d\d\s+edgar/", riga)
                    if m: ciks.setdefault(int(m.group(1)), p[0])
    pd.DataFrame(sorted(ciks.items()), columns=["cik", "modulo"]).to_csv(D / "fondi_cik.csv", index=False)
    print("società con moduli da fondo", len(ciks))




def indici():
    """Moduli esteri (con la data) e ragioni sociali dei 10-K e 10-Q, indici trimestrali della SEC 2014-2024."""
    E_, N = [], []
    for anno in range(2014, 2025):
        for q in range(1, 5):
            for t in range(5):
                time.sleep(2.0)
                r = requests.get(f"https://www.sec.gov/Archives/edgar/full-index/{anno}/QTR{q}/form.gz", headers=UA, timeout=180)
                if r.status_code == 200: break
                print("SEC", r.status_code, flush=True); time.sleep(10 * (t + 1))
            else: raise RuntimeError("SEC non risponde")
            for riga in gzip.decompress(r.content).decode("latin-1").splitlines():
                m = re.match(r"^(20-F|40-F|6-K|10-K|10-Q)(/A)?\s+(.*?)\s+(\d+)\s+(\d{4}-\d\d-\d\d)\s+edgar/", riga)
                if not m: continue
                if m.group(1) in ("10-K", "10-Q"): N.append((int(m.group(4)), m.group(5), m.group(3)))
                else: E_.append((int(m.group(4)), m.group(5), m.group(1)))
    pd.DataFrame(E_, columns=["cik", "data", "modulo"]).to_parquet(D / "esteri.parquet", index=False)
    pd.DataFrame(N, columns=["cik", "data", "nome"]).to_parquet(D / "nomi_sec.parquet", index=False)
    print("moduli esteri", len(E_), "10-K e 10-Q", len(N))


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    globals()[sys.argv[1]]()
