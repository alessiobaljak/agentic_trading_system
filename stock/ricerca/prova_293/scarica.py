"""Prova 293: conteggi dei reclami (CFPB) per società e mese di ricevimento, 2015-2024. Una richiesta al secondo al massimo.
Uso: python3 -m stock.ricerca.prova_293.scarica"""
import json
import time
from pathlib import Path
import pandas as pd
import requests

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p293")
URL = "https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/"


def chiedi(da, a):
    f = DATI / f"risposta_{da}_{a}.json"
    if f.exists():
        return json.loads(f.read_text())
    for k in range(4):
        time.sleep(1.2)
        r = requests.get(URL, params={"date_received_min": da, "date_received_max": a, "size": 0}, timeout=180)
        if r.ok:
            d = r.json()
            f.write_text(json.dumps({"hits": {"total": d["hits"]["total"]}, "aggregations": {"company": d["aggregations"]["company"]}}))
            print(da, a, round(r.elapsed.total_seconds()), flush=True)
            return d
        time.sleep(15 * (k + 1))
    r.raise_for_status()


def main():
    DATI.mkdir(parents=True, exist_ok=True)
    righe, controllo = [], []
    for m in pd.period_range("2015-01", "2024-12", freq="M"):
        d = chiedi(str(m.start_time.date()), str(m.end_time.date()))
        b = d["aggregations"]["company"]["company"]["buckets"]
        righe += [(str(m), x["key"], x["doc_count"]) for x in b]
        controllo.append((str(m), d["hits"]["total"]["value"], sum(x["doc_count"] for x in b), len(b)))
    pd.DataFrame(righe, columns=["mese", "societa", "reclami"]).to_csv(DATI / "reclami_mese.csv.gz", index=False)
    pd.DataFrame(controllo, columns=["mese", "totale", "somma", "nomi"]).to_csv(DATI / "controllo_scarico.csv", index=False)
    # date_received_max è compreso (controllato il 31/12/2026: 1/4/2019 da solo 873, 1-2 aprile 1944): ogni mese va dal primo all'ultimo giorno
    k = pd.DataFrame(controllo, columns=["mese", "totale", "somma", "nomi"])
    for f in DATI.glob("risposta_*.json"):
        f.unlink()
    print("mesi", len(k), "righe", len(righe), "mesi con somma diversa dal totale", int((k.totale != k.somma).sum()), "totale", int(k.totale.sum()))


if __name__ == "__main__":
    main()
