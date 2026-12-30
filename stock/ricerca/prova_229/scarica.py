"""Prova 229: ricerca a testo intero della SEC (8-K) e scarico dei documenti. Nessun prezzo. Al massimo 1 richiesta ogni 2 secondi.
Uso: python3 -m stock.ricerca.prova_229.scarica cerca|documenti"""
import gzip, json, re, sys, time
from pathlib import Path
from urllib.parse import quote
import pandas as pd

from stock.ricerca.prova_225.scarica import get, pulisci, url_di

QUI = Path(__file__).resolve().parent
D = QUI.parent / "dati" / "p229"
FORME = ["will host an {}", "will host its {}", "announces {}", "will hold an {}", "to host {}", "{} will be held"]
FRASI = (["will host an investor day", "will host its investor day", "announces investor day", "will host an analyst day",
          "will hold an investor day", "to host investor day", "investor day will be held"]
         + [f.format("analyst and investor day") for f in FORME])


def cerca():
    righe, conti = {}, []
    for q in FRASI:
        for anno in range(2016, 2025):
            da = 0
            while True:
                url = ("https://efts.sec.gov/LATEST/search-index?q=%s&forms=8-K&dateRange=custom&startdt=%d-01-01&enddt=%d-12-31&from=%d"
                       % (quote(f'"{q}"'), anno, anno, da))
                j = None
                for t in range(6):
                    r = get(url)
                    j = r.json().get("hits") if r is not None and r.status_code == 200 else None
                    if j is not None and (j["hits"] or j["total"]["value"] <= da): break
                    time.sleep(3 * (t + 1))
                if j is None: raise RuntimeError("ricerca senza risposta " + url)
                tot = j["total"]["value"]
                if tot >= 10000: raise RuntimeError("troppi risultati " + url)
                for h in j["hits"]:
                    s = h["_source"]
                    righe.setdefault(h["_id"], dict(id=h["_id"], data=s["file_date"], tipo=s.get("file_type"), cik=int(s["ciks"][0]),
                                                    sic=(s.get("sics") or [""])[0], nome=(s.get("display_names") or [""])[0], frase=q))
                da += len(j["hits"])
                if not j["hits"] or da >= tot: break
            conti.append((q, anno, tot, da))
        print(q, len(righe), flush=True)
    d = pd.DataFrame(righe.values()).sort_values(["data", "id"])
    assert d.data.max() <= "2024-12-31"
    d.to_csv(D / "ricerca.csv", index=False)
    pd.DataFrame(conti, columns=["q", "anno", "totale", "letti"]).to_csv(QUI / "ricerca_conti.csv", index=False)
    c = pd.DataFrame(conti, columns=["q", "a", "t", "l"]); print("documenti", len(d), "dichiarati", c.t.sum(), "letti", c.l.sum())


def pezzi(t):
    """I tratti intorno a «investor day» / «analyst day»."""
    u = []
    for m in re.finditer(r"(investor|analyst)s?['’]?\s+(and\s+\w+\s+)?day", t, re.I):
        a, b = max(m.start() - 600, 0), m.end() + 600
        if u and a <= u[-1][1]: u[-1][1] = max(u[-1][1], b)
        else: u.append([a, b])
    return [t[a:b] for a, b in u][:15]


def scarica(tabella, nome):
    f = D / nome; fatti = set()
    if f.exists():
        with gzip.open(f, "rt") as g:
            for x in g:
                y = json.loads(x)
                if y["stato"] != "non scaricato": fatti.add(y["id"])
    da_fare = [r for r in tabella.to_dict("records") if r["id"] not in fatti]; t0 = time.time()
    print("documenti", len(tabella), "da fare", len(da_fare), flush=True)
    for i, r in enumerate(da_fare):
        if not re.search(r"\.(htm|html|txt)$", r["id"], re.I): o = dict(id=r["id"], stato="non testo")
        else:
            x = get(url_di(r))
            if x is None or x.status_code != 200: o = dict(id=r["id"], stato="non scaricato")
            else:
                t = pulisci(x.text); o = dict(id=r["id"], stato="ok", pezzi=pezzi(t))
        with gzip.open(f, "at") as g: g.write(json.dumps(o) + "\n")
        if i % 200 == 199: print(i + 1, round(time.time() - t0), flush=True)
    print("fatti", len(da_fare), "secondi", round(time.time() - t0))


if __name__ == "__main__":
    if sys.argv[1] == "cerca": cerca()
    else: scarica(pd.read_csv(D / "ricerca.csv"), "documenti.jsonl.gz")
