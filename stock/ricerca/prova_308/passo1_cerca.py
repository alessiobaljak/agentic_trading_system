"""Passo 1: tutti i moduli 8-K con la voce 3.02 dal 2015 al 2024, dalla ricerca nel testo della SEC, a fette di un mese. Riparte da dove era."""
import gzip, json
import pandas as pd
from stock.ricerca.prova_308.comune import D, FTS, chiedi

D.mkdir(parents=True, exist_ok=True)
(D / "mesi").mkdir(exist_ok=True)
for mese in pd.period_range("2015-01", "2024-12", freq="M"):
    f = D / "mesi" / f"{mese}.json.gz"
    if f.exists():
        continue
    da, hit, letti, totale = 0, [], 0, None
    while True:
        p = dict(q='"Unregistered Sales of Equity Securities"', forms="8-K", dateRange="custom", startdt=str(mese.start_time.date()), enddt=str(mese.end_time.date()))
        if da:
            p["from"] = da
        h = chiedi(FTS, p).json()["hits"]
        totale = h["total"]
        for x in h["hits"]:
            s = x["_source"]
            letti += 1
            if "3.02" in (s.get("items") or []):
                hit.append([s["ciks"], s["file_date"], s["adsh"], s.get("form"), s.get("items"), s.get("sics"), s.get("display_names")])
        da += 100
        if not h["hits"] or da >= h["total"]["value"]:
            break
    f.write_bytes(gzip.compress(json.dumps(dict(totale=totale, letti=letti, hit=hit)).encode()))
    print(mese, totale["value"], totale.get("relation"), letti, len({x[2] for x in hit}), flush=True)
print("fatto")
