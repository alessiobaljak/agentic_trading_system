"""Per ogni anno cerca nei depositi SEC una frase che nomina la classifica Russell e la data attesa (da verificare), e stampa la prima conferma. Niente file."""
import html, re, sys, time
from stock.ricerca.prova_253.cerca_sec import prendi

ATTESE = {2015: ("May 29",), 2016: ("May 27",), 2017: ("May 12",), 2018: ("May 11",), 2019: ("May 10",), 2020: ("May 8",), 2021: ("May 7",), 2022: ("May 6",), 2023: ("April 28",), 2024: ("April 30",)}

for anno in (int(x) for x in sys.argv[1:]):
    d = ATTESE[anno][0]; trovato = False
    for frase, inizio in ((f'"Russell" "rank day" "{d}"', f"{anno}-04-01"), (f'"Russell 3000" "as of {d}"', f"{anno}-05-01"), (f'"Russell reconstitution" "{d}"', f"{anno}-04-01"), (f'"Russell 2000" "{d}, {anno}" "rank"', f"{anno}-03-01")):
        for tentativo in (1, 2):
            r = prendi("https://efts.sec.gov/LATEST/search-index", params={"q": frase, "dateRange": "custom", "startdt": inizio, "enddt": f"{anno}-07-31"})
            if r.ok: break
        hits = r.json().get("hits", {}).get("hits", []) if r.ok else []
        for h in hits[:10]:
            adsh, nome = h["_id"].split(":")
            u = f"https://www.sec.gov/Archives/edgar/data/{h['_source']['ciks'][0].lstrip('0')}/{adsh.replace('-', '')}/{nome}"
            t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", prendi(u).text)))
            for x in re.finditer(rf"{d}\b", t):
                pezzo = t[max(0, x.start() - 200):x.end() + 120]
                if re.search(r"Russell", t[max(0, x.start() - 700):x.end() + 500]) and re.search(r"rank|market[ -]cap|capitali[sz]ation", pezzo, flags=re.I):
                    print(anno, u, h["_source"].get("file_date")); print("    ", pezzo); trovato = True
                    break
            if trovato: break
        if trovato: break
    if not trovato: print(anno, "non trovato")
