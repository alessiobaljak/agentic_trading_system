"""Prova 317, scarico. Aste del Tesoro (tutte le emissioni fino al 31/12/2024) e aste di chiusura di SPY e QQQ (Alpaca, 2016-2024).
Uso, dalla radice del repository: python3 -m stock.ricerca.prova_317.scarica"""
import json, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli

DATI = Path(__file__).resolve().parents[1] / "dati" / "p317"
URL = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"
CAMPI = "cusip,security_type,issue_date,maturity_date,auction_date,announcemt_date,offering_amt,total_accepted"


def tesoro():
    righe, pagina = [], 1
    while True:
        r = requests.get(URL, params={"fields": CAMPI, "filter": "issue_date:lte:2024-12-31", "sort": "issue_date", "page[size]": 10000, "page[number]": pagina},
                         headers={"User-Agent": "ricerca-azioni"}, timeout=120)
        r.raise_for_status(); j = r.json(); righe += j["data"]
        time.sleep(2)
        if pagina >= int(j["meta"]["total-pages"]): break
        pagina += 1
    d = pd.DataFrame(righe); d.to_csv(DATI / "emissioni.csv.gz", index=False)
    print("emissioni", len(d), "attese", j["meta"]["total-count"], "dal", d.issue_date.min(), "al", d.issue_date.max())


def aste():
    R, tok = [], None
    while True:
        p = dict(symbols="SPY,QQQ", start="2016-01-01", end="2024-12-31T23:59:00Z", limit=10000, feed="sip")
        if tok: p["page_token"] = tok
        j = chiedi("v2/stocks/auctions", p)
        for s, L in (j.get("auctions") or {}).items():
            for x in L:
                R.append((s, x["d"], *scegli([y for y in (x.get("c") or []) if y["t"][:10] == x["d"]])))
        tok = j.get("next_page_token")
        time.sleep(4)
        if not tok: break
    d = pd.DataFrame(R, columns=["sim", "g", "ch", "ch_n", "ch_x"]); d.to_csv(DATI / "chiusure.csv", index=False)
    print("aste", d.groupby("sim").g.agg(["size", "min", "max"]).to_dict("index"), "senza prezzo", int(d.ch.isna().sum()))


if __name__ == "__main__":
    tesoro(); aste()
