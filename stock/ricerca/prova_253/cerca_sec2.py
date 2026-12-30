"""Cerca nei depositi SEC le frasi col giorno di classifica (una richiesta al secondo, niente file). Uso: ... cerca_sec2 <anno> <frase> [<frase> ...]"""
import html, re, sys, time, requests
from stock.ricerca.prova_253.cerca_sec import prendi

MESE = r"(April|May|June) \d{1,2}"
CHIAVE = rf"(rank[ -]day|ranking day|rank date|as of the (close|end) of [^.]{{0,40}}{MESE}|market capitalization[^.]{{0,60}}{MESE}|{MESE}[^.]{{0,60}}rank|rank[^.]{{0,80}}{MESE})"
anno = sys.argv[1]
visti = set(); n = 0
for frase in sys.argv[2:]:
    r = prendi("https://efts.sec.gov/LATEST/search-index", params={"q": frase, "dateRange": "custom", "startdt": f"{anno}-03-01", "enddt": f"{anno}-07-31"})
    hits = r.json().get("hits", {}).get("hits", []) if r.ok else []
    print(frase, "codice", r.status_code, len(hits))
    for h in hits[:8]:
        adsh, nome = h["_id"].split(":")
        u = f"https://www.sec.gov/Archives/edgar/data/{h['_source']['ciks'][0].lstrip('0')}/{adsh.replace('-', '')}/{nome}"
        if u in visti: continue
        visti.add(u)
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", prendi(u).text)))
        if "Russell" not in t: continue
        for x in re.finditer(CHIAVE, t, flags=re.I):
            pezzo = t[max(0, x.start() - 120):x.end() + 100]
            if "Russell" in t[max(0, x.start() - 1500):x.end() + 1500] and re.search(MESE, pezzo):
                print(u); print("   ", pezzo); n += 1
                break
        if n >= 3: break
    if n >= 3: break
