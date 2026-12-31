"""Prova 299: scarico dei dati propri (operazioni societarie, IWM non corretto, moduli dei fondi). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_299.scarica societarie | iwm | fondi
Alpaca: al massimo 13 richieste al minuto. SEC: 1 ogni 2 secondi. Niente prezzi dopo il 31/12/2024 (i cambi di simbolo servono solo a riconoscere le serie)."""
import gzip, re, sys, time
from pathlib import Path
import pandas as pd, requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p299")
BASE = "https://data.alpaca.markets/"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
_ultima = [0.0]


def chiedi(via, par):
    for t in range(10):
        attesa = _ultima[0] + 4.6 - time.time()
        if attesa > 0: time.sleep(attesa)
        _ultima[0] = time.time()
        r = requests.get(BASE + via, params=par, timeout=120)
        if r.status_code == 429 or r.status_code >= 500: time.sleep(20 * (t + 1)); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError("Alpaca non risponde")


def azioni(tipi, da, a):
    out, tok = [], None
    while True:
        p = dict(types=tipi, start=da, end=a, limit=1000)
        if tok: p["page_token"] = tok
        j = chiedi("v1/corporate-actions", p)
        for k, v in (j.get("corporate_actions") or {}).items():
            out += [dict(x, tipo=k) for x in v]
        tok = j.get("next_page_token")
        if not tok: return pd.DataFrame(out)


def societarie():
    s = azioni("forward_split,reverse_split,unit_split,stock_dividend,spin_off", "2016-01-01", "2024-12-31")
    s.drop(columns=[c for c in ("id",) if c in s]).astype(str).to_csv(D / "frazionamenti.csv", index=False)
    m = azioni("cash_merger,stock_merger,stock_and_cash_merger", "2016-01-01", "2024-12-31")
    m.drop(columns=[c for c in ("id",) if c in m]).astype(str).to_csv(D / "fusioni.csv", index=False)
    n = azioni("name_change", "2016-01-01", "2026-12-30")
    n[[c for c in ("old_symbol", "new_symbol", "process_date") if c in n]].to_csv(D / "cambi_simbolo.csv", index=False)
    print("frazionamenti", s.tipo.value_counts().to_dict(), "fusioni", len(m), "cambi", len(n))


def iwm():
    for agg in ("raw", "all"):
        j = chiedi("v2/stocks/bars", dict(symbols="IWM", timeframe="1Day", start="2016-01-01", end="2024-12-31T23:59:00Z", adjustment=agg, limit=10000, feed="sip"))
        assert not j.get("next_page_token")
        d = pd.DataFrame(j["bars"]["IWM"]); d["data"] = d.t.str[:10]
        d[["data", "c"]].to_csv(D / f"iwm_{agg}.csv", index=False)
        print("IWM", agg, len(d), d.data.iloc[0], d.data.iloc[-1])


def fondi():
    forme = ("N-CSR", "N-CSRS", "N-CEN", "N-Q", "NPORT-P", "N-2", "N-2/A")
    ciks = {}
    for anno in range(2016, 2025):
        for q in range(1, 5):
            for t in range(4):
                time.sleep(2.0)
                r = requests.get(f"https://www.sec.gov/Archives/edgar/full-index/{anno}/QTR{q}/form.gz", headers=UA, timeout=180)
                if r.status_code == 200: break
                print("SEC", r.status_code, flush=True); time.sleep(15 * (t + 1))
            else: raise RuntimeError("SEC non risponde")
            for riga in gzip.decompress(r.content).decode("latin-1").splitlines():
                p = riga.split()
                if p and p[0] in forme:
                    m = re.search(r"(\d+)\s+\d{4}-\d\d-\d\d\s+edgar/", riga)
                    if m: ciks.setdefault((int(m.group(1)), p[0]), 0)
    pd.DataFrame(sorted(ciks), columns=["cik", "modulo"]).to_csv(D / "fondi_cik.csv", index=False)
    print("società con moduli da fondo", len({c for c, _ in ciks}))


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    {"societarie": societarie, "iwm": iwm, "fondi": fondi}[sys.argv[1]]()
