"""Conta (senza prezzi) i depositi 8-K che annunciano una giornata con gli investitori. Solo anni <= 2024."""
import json
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "ricerca-accademica contatto@example.com"}
FRASI = ["will host an investor day", "will host its investor day", "announces investor day",
         "will host an analyst day", "will hold an investor day", "to host investor day",
         "investor day will be held"]


def cerca(frase, anno, da=0):
    u = "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(
        {"q": '"%s"' % frase, "forms": "8-K", "dateRange": "custom",
         "startdt": f"{anno}-01-01", "enddt": f"{anno}-12-31", "from": da})
    for k in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
            time.sleep(1.1)
            return d
        except Exception:
            time.sleep(3 + 3 * k)
    return None


for anno in (2017, 2019, 2023):
    visti, perse = set(), 0
    for frase in FRASI:
        da = 0
        while da < 300:
            d = cerca(frase, anno, da)
            if d is None:
                perse += 1
                break
            righe = d["hits"]["hits"]
            for x in righe:
                s = x["_source"]
                visti.add((s["ciks"][0], s["file_date"][:7]))
            da += 100
            if len(righe) < 100:
                break
    print(anno, "societa-mese", len(visti), "societa", len({c for c, _ in visti}), "richieste perse", perse)
