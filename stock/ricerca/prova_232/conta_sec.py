"""Solo conteggi: depositi SEC (ricerca a testo pieno) per trovare la materia prima, fino al 2024. Al massimo 1 richiesta al secondo."""
import sys
import time

import requests

H = {"User-Agent": "ricerca-azioni contatto@example.com"}


def conta(q, forme="", anno=2019):
    p = {"q": q, "dateRange": "custom", "startdt": f"{anno}-01-01", "enddt": f"{anno}-12-31"}
    if forme:
        p["forms"] = forme
    r = requests.get("https://efts.sec.gov/LATEST/search-index", params=p, headers=H, timeout=60)
    time.sleep(1.2)
    return r.json()["hits"]["total"]["value"] if r.ok else r.status_code


if __name__ == "__main__":
    for a in sys.argv[1:]:
        q, f = a.split("|")
        print(q, f, [conta(q, f, y) for y in (2016, 2019, 2022, 2024)])
