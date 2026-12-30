"""Controllo di disponibilità (solo conteggi): scambi uno a uno di Alpaca nel 2016 e nel 2024, quanti sono fuori borsa (codice D)
con il prezzo al di sotto del centesimo, e quante pagine da 10.000 servono. Nessun rendimento."""
import time

import requests

U = "https://data.alpaca.markets/v2/stocks/{}/trades"


def giorno(simbolo, data, dalle="14:30:00", alle="21:00:00"):
    p = dict(start=f"{data}T{dalle}Z", end=f"{data}T{alle}Z", limit=10000, feed="sip")
    tot = d = sub = pagine = 0
    while True:
        r = requests.get(U.format(simbolo), params=p, timeout=60)
        if r.status_code == 429:
            time.sleep(20)
            continue
        r.raise_for_status()
        j = r.json()
        pagine += 1
        for t in j.get("trades") or []:
            tot += 1
            if t["x"] == "D":
                d += 1
                z = round((t["p"] * 100) % 1, 4)
                if 0.001 < z < 0.999 and not 0.4 < z < 0.6:
                    sub += 1
        if not j.get("next_page_token") or pagine >= 40:
            return tot, d, sub, pagine
        p["page_token"] = j["next_page_token"]
        time.sleep(0.4)


if __name__ == "__main__":
    for s in ["CROX", "DECK", "AAL"]:
        for g in ["2016-03-08", "2024-03-05"]:
            print(s, g, "scambi, fuori borsa, sotto il centesimo, pagine:", giorno(s, g))
