"""Prova 109, periodo chiuso 2025-2026 (stesso codice di scarica.py; cambiano solo la data di fine, 11/12/2026, la cartella di destinazione dati_chiuso/ e la fine di vault.FINE_SVILUPPO a runtime).
Scarica i raggruppamenti di azioni (reverse_splits, Alpaca) 2016-2024 e le barre giornaliere (raw e split) dei loro simboli, più SPY e IWM.
Solo letture di dati su data.alpaca.markets (le chiavi le mette il proxy). Tutto tagliato con vault.taglia (fine all'11/12/2026).
Lancio: python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_109/scarica.py"""
import sys, time
import pandas as pd, requests
from pathlib import Path
sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca import vault
vault.FINE_SVILUPPO = pd.Timestamp("2026-12-11")
assert vault.aperta(109), "prova 109 non aperta"

DATI = Path(__file__).resolve().parent / "dati_chiuso"; DATI.mkdir(exist_ok=True)
EVENTI = DATI / "eventi_reverse_split.csv"
BASE = "https://data.alpaca.markets"


def get(url, par):
    for t in range(8):
        r = requests.get(url, params=par, timeout=90)
        if r.status_code == 400: return None
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 * (t + 1)); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError("troppi tentativi " + url)


def eventi():
    if EVENTI.exists(): return pd.read_csv(EVENTI, parse_dates=["ex_date"], dtype={"symbol": str}, keep_default_na=False)
    righe = []
    for anno in range(2016, 2027):
        pagina = None
        while True:
            par = {"types": "reverse_split", "start": f"{anno}-01-01", "end": f"{anno}-12-31" if anno < 2026 else "2026-12-11", "limit": 1000}
            if pagina: par["page_token"] = pagina
            j = get(BASE + "/v1/corporate-actions", par)
            righe += j["corporate_actions"].get("reverse_splits", [])
            pagina = j.get("next_page_token")
            if not pagina: break
    d = pd.DataFrame(righe)[["symbol", "ex_date", "process_date", "old_rate", "new_rate"]]
    d["ex_date"] = pd.to_datetime(d["ex_date"])
    d = vault.taglia(d.set_index("ex_date")).reset_index().drop_duplicates(["symbol", "ex_date", "old_rate", "new_rate"])
    d = d[d["symbol"].astype(str).str.len() > 0]
    d.to_csv(EVENTI, index=False)
    return pd.read_csv(EVENTI, parse_dates=["ex_date"], dtype={"symbol": str}, keep_default_na=False)


def barre(simboli, adj):
    f = DATI / f"barre_{adj}.csv.gz"
    fatto = set(pd.read_csv(f, usecols=["simbolo"], dtype=str, keep_default_na=False)["simbolo"]) if f.exists() else set()
    simboli = [s for s in simboli if s not in fatto]
    for i in range(0, len(simboli), 40):
        lotto = simboli[i:i + 40]; righe, pagina = [], None
        while True:
            par = {"symbols": ",".join(lotto), "timeframe": "1Day", "start": "2015-06-01", "end": "2026-12-12", "limit": 10000, "adjustment": adj, "feed": "sip"}
            if pagina: par["page_token"] = pagina
            j = get(BASE + "/v2/stocks/bars", par)
            if j is None:   # simbolo non valido nel lotto: uno alla volta, i non validi restano senza barre
                j = {"bars": {}, "next_page_token": None}
                for s1 in lotto:
                    p1 = {k: v for k, v in par.items() if k != "page_token"}; p1["symbols"] = s1
                    while True:
                        j1 = get(BASE + "/v2/stocks/bars", p1)
                        if j1 is None: break
                        for s, bb in (j1.get("bars") or {}).items(): j["bars"].setdefault(s, []).extend(bb)
                        if not j1.get("next_page_token"): break
                        p1["page_token"] = j1["next_page_token"]
            for s, bb in (j.get("bars") or {}).items():
                for b in bb: righe.append({"simbolo": s, "data": b["t"][:10], "open": b["o"], "close": b["c"], "volume": b["v"]})
            pagina = j.get("next_page_token")
            if not pagina: break
        d = pd.DataFrame(righe, columns=["simbolo", "data", "open", "close", "volume"])
        d["data"] = pd.to_datetime(d["data"]); d = vault.taglia(d.set_index("data")).reset_index()
        # i simboli senza nessuna barra si segnano con una riga vuota, per non richiederli di nuovo
        vuoti = pd.DataFrame({"simbolo": [s for s in lotto if s not in set(d["simbolo"])]})
        d = pd.concat([d, vuoti])
        d.to_csv(f, mode="a", header=not f.exists(), index=False)
        print(adj, i + len(lotto), "/", len(simboli) + 0, flush=True)


def spy_tutto():
    """SPY con aggiustamento «all» (dividendi compresi) 2016-01-01 / 2026-12-12, per lo SPY tenuto (nella prova: dati_comuni.barre_alpaca, che scrive fuori dalla cartella)."""
    f = DATI / "spy_all.csv"
    if f.exists(): return
    righe, pagina = [], None
    while True:
        par = {"symbols": "SPY", "timeframe": "1Day", "start": "2016-01-01", "end": "2026-12-12", "limit": 10000, "adjustment": "all", "feed": "sip"}
        if pagina: par["page_token"] = pagina
        j = get(BASE + "/v2/stocks/bars", par)
        righe += (j.get("bars") or {}).get("SPY", [])
        pagina = j.get("next_page_token")
        if not pagina: break
    d = pd.DataFrame(righe).rename(columns={"t": "data", "c": "Close"})[["data", "Close"]]
    d["data"] = pd.to_datetime(d["data"]).dt.tz_localize(None).dt.normalize()
    d = vault.taglia(d.set_index("data")).reset_index()
    d.to_csv(f, index=False)


def main():
    ev = eventi()
    sims = sorted(set(ev["symbol"]) | {"SPY", "IWM"})
    print(len(ev), "raggruppamenti;", len(sims), "simboli")
    for adj in ("raw", "split"): barre(sims, adj)
    spy_tutto()
    print("FINITO")

if __name__ == "__main__":
    main()
