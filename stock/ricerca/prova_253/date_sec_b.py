"""Conferme nei comunicati delle società: giorno di ricostituzione e giorno di classifica. Niente file. Uso: ... date_sec_b <anno> <frase> <espressione>"""
import html, re, sys
from stock.ricerca.prova_253.cerca_sec import prendi

anno, frase, rx = sys.argv[1:4]
for tentativo in (1, 2, 3):
    r = prendi("https://efts.sec.gov/LATEST/search-index", params={"q": frase, "dateRange": "custom", "startdt": f"{anno}-04-01", "enddt": f"{anno}-07-31"})
    if r.ok: break
hits = r.json().get("hits", {}).get("hits", []) if r.ok else []
print(anno, "codice", r.status_code, len(hits)); n = 0
for h in hits[:14]:
    adsh, nome = h["_id"].split(":")
    u = f"https://www.sec.gov/Archives/edgar/data/{h['_source']['ciks'][0].lstrip('0')}/{adsh.replace('-', '')}/{nome}"
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", prendi(u).text)))
    x = re.search(rx, t, flags=re.I)
    if x:
        print(u, h["_source"].get("file_date")); print("    ", t[max(0, x.start() - 130):x.end() + 90]); n += 1
    if n >= 2: break
