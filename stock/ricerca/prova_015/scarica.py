"""Prova 15: scarica le date di stacco (cash_dividends) di Alpaca per i simboli dell'universo, 2015-2024 (taglia dopo il 2024)."""
import time, requests, pandas as pd
from pathlib import Path
from stock.ricerca import dati_comuni as dc, vault
OUT = dc.DATI / "p15_dividendi_alpaca.csv.gz"
def main():
    if OUT.exists(): return
    simboli = sorted(dc.universo_mensile(500)["simbolo"].unique())
    righe = []
    for i in range(0, len(simboli), 50):
        pagina = None
        while True:
            par = {"symbols": ",".join(simboli[i:i+50]), "types": "cash_dividend", "start": "2015-01-01", "end": "2024-12-31", "limit": 1000}
            if pagina: par["page_token"] = pagina
            r = requests.get("https://data.alpaca.markets/v1/corporate-actions", params=par, timeout=90)
            if r.status_code == 429: time.sleep(5); continue
            if r.status_code == 400:
                print("400", r.text[:200]); break
            r.raise_for_status(); j = r.json()
            righe += j["corporate_actions"].get("cash_dividends", [])
            pagina = j.get("next_page_token")
            if not pagina: break
    d = pd.DataFrame(righe)[["symbol", "ex_date", "process_date", "rate", "special", "foreign"]]
    d["ex_date"] = pd.to_datetime(d["ex_date"]); d = d[d["ex_date"] <= vault.FINE_SVILUPPO]
    d.to_csv(OUT, index=False)
    print(len(simboli), "simboli;", len(d), "stacchi;", d.symbol.nunique(), "simboli con almeno uno")
if __name__ == "__main__": main()
