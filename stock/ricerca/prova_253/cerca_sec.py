"""Cerca nei depositi SEC (ricerca a testo pieno) le frasi sul giorno di classifica e di ricostituzione Russell, un anno alla volta.
Al massimo 1 richiesta al secondo, con lo User-Agent generico. Non salva nulla. Uso: python3 -m stock.ricerca.prova_253.cerca_sec <anno> [frase]"""
import html
import re
import sys
import time

import requests

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}


def prendi(u, **k):
    time.sleep(1.1)
    return requests.get(u, headers=UA, timeout=60, **k)


if __name__ == "__main__":
    anno = sys.argv[1]
    frase = sys.argv[2] if len(sys.argv) > 2 else '"Russell reconstitution" "rank day"'
    r = prendi("https://efts.sec.gov/LATEST/search-index", params={"q": frase, "dateRange": "custom", "startdt": f"{anno}-03-01", "enddt": f"{anno}-07-31"})
    hits = r.json().get("hits", {}).get("hits", []) if r.ok else []
    print("codice", r.status_code, "documenti", len(hits))
    visti = 0
    for h in hits[:12]:
        adsh, nome = h["_id"].split(":")
        cik = h["_source"]["ciks"][0].lstrip("0")
        u = f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}/{nome}"
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", prendi(u).text)))
        m = re.search(r"rank[ -]day|reconstitution", t, flags=re.I)
        pezzi = [x for x in re.finditer(r"(rank[ -]day|ranking day|reconstitution)[^.]{0,120}?(April|May|June) \d{1,2}|(April|May|June) \d{1,2}[^.]{0,90}?(rank[ -]day|ranking day|reconstitution)", t, flags=re.I)][:2]
        if pezzi:
            print(u, h["_source"].get("file_date"))
            for x in pezzi:
                print("   ", t[max(0, x.start() - 80):x.end() + 60])
            visti += 1
        if visti >= 3:
            break
