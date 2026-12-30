"""Controllo di disponibilità (solo conteggi): annunci della data dei conti nelle notizie storiche di Alpaca, fino al 2024."""
import re
import requests

U = "https://data.alpaca.markets/v1beta1/news"
CERCA = r"(?i)(schedul|sees .*earnings|(to|will) (report|announce|release|host).*(earnings|results|quarter)|earnings (date|call|release date))"
for s, a, b in [("AAPL", "2016-03-01", "2016-04-30"), ("AZO", "2018-01-01", "2018-12-31"), ("CSCO", "2023-01-01", "2023-12-31")]:
    r = requests.get(U, params=dict(symbols=s, start=a, end=b, limit=50), timeout=60)
    j = r.json()
    print(r.status_code, s, len(j.get("news", [])), bool(j.get("next_page_token")))
    for n in [n for n in j.get("news", []) if re.search(CERCA, n["headline"])][:6]:
        print("  ", n["created_at"][:16], n["headline"][:110])
