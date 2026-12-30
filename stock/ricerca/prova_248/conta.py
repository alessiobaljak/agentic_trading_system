"""Solo conteggio dei casi (nessun prezzo, nessun rendimento), 2016-2024, da EDGAR full-text search."""
import json
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}


def chiedi(**p):
    u = "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(p)
    for giro in range(5):
        time.sleep(0.6 + 3 * giro)
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except urllib.error.HTTPError:
            if giro == 4:
                raise


def societa(testo, forma, anno):
    trovate = set()
    for off in range(0, 500, 100):
        p = dict(q=testo, forms=forma, dateRange="custom", startdt=f"{anno}-01-01", enddt=f"{anno}-12-31")
        if off:
            p["from"] = off
        righe = chiedi(**p)["hits"]["hits"]
        for x in righe:
            trovate.update(x["_source"]["ciks"])
        if len(righe) < 100:
            break
    return trovate


if __name__ == "__main__":
    for anno in range(2016, 2025):
        k = societa('"emerged from chapter 11" "new common stock"', "8-K", anno)
        a = societa('"plan of reorganization"', "8-A12B", anno)
        print(anno, "8-K", len(k), "8-A12B", len(a), flush=True)
