"""Prova 147: ricerca nel testo SEC e pezzi di testo dei documenti. Nessun rendimento. Uso: python3 -m stock.ricerca.prova_147.scarica cerca|documenti"""
import gzip, json, re, sys, threading, time, html
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests

D = Path(__file__).resolve().parent.parent / "dati" / "p147"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
_lucchetto = threading.Lock(); _ultimo = [0.0]


def get(url, **kw):
    """Al massimo 2,8 richieste al secondo in tutto, anche fra fili diversi."""
    for k in range(8):
        with _lucchetto:
            attesa = _ultimo[0] + 0.36 - time.time()
            if attesa > 0: time.sleep(attesa)
            _ultimo[0] = time.time()
        try: r = requests.get(url, headers=UA, timeout=60, **kw)
        except requests.RequestException: time.sleep(3 * (k + 1)); continue
        if r.status_code == 200: return r
        if r.status_code == 404: return None
        time.sleep(4 * (k + 1))
    return None


def cerca():
    righe, conti = {}, []
    for mese in pd.period_range("2016-01", "2024-12", freq="M"):
        da = 0; tot = None
        while True:
            par = {"q": '"rounded up" "reverse stock split"', "forms": "8-K,6-K", "dateRange": "custom",
                   "startdt": str(mese.start_time.date()), "enddt": str(mese.end_time.date()), "from": da}
            for tentativo in range(6):
                r = get("https://efts.sec.gov/LATEST/search-index", params=par)
                j = r.json().get("hits") if r is not None else None
                if j is not None and (j["hits"] or j["total"]["value"] <= da): break
                time.sleep(3 * (tentativo + 1))
            if j is None: raise RuntimeError(f"ricerca senza risposta {par}")
            tot = j["total"]["value"]
            for h in j["hits"]:
                s = h["_source"]
                righe[h["_id"]] = dict(id=h["_id"], data=s["file_date"], modulo=s.get("form"), tipo=s.get("file_type"), cik=int(s["ciks"][0]), nomi=" | ".join(s.get("display_names", [])))
            da += len(j["hits"])
            if not j["hits"] or da >= tot: break
        conti.append((str(mese), tot, da))
        if len(conti) % 12 == 0: print(mese, len(righe), flush=True)
    pd.DataFrame(righe.values()).sort_values(["data", "id"]).to_csv(D / "risultati_ricerca.csv", index=False)
    pd.DataFrame(conti, columns=["mese", "totale", "letti"]).to_csv(D / "ricerca_mesi.csv", index=False)
    c = pd.DataFrame(conti, columns=["m", "t", "l"]); print("documenti", len(righe), "| mesi", len(c), "| totale dichiarato", c.t.sum(), "| mesi vuoti", int((c.t == 0).sum()))


def pulisci(testo):
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", testo)
    t = re.sub(r"(?i)</?(p|div|br|tr|table|li|h\d|td)\b[^>]*>", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    t = re.sub("[\u2010-\u2015\u2212]", "-", t)
    return re.sub(r"\s+", " ", t)


CHIAVI = [(r"round(?:ed|ing)?[\s-]+(?:\w+\s+){0,2}?up\b", 450, 8), (r"cash in lieu", 300, 4), (r"split[- ]adjusted", 350, 5),
          (r"(?:reverse (?:stock |share )?split|share consolidation)[^.]{0,200}(?:effective|take effect|begin)", 350, 5), (r"(?:effective|begin trading)[^.]{0,200}reverse (?:stock |share )?split", 350, 5),
          (r"(?:trading symbol|under the (?:ticker |trading )?symbol|(?:Nasdaq|NASDAQ|NYSE|OTCQB|OTCQX|OTC)[^.]{0,30}:\s*[A-Z]{1,6}\b)", 150, 4),
          (r"(?:one|1)[\s-]*(?:\(1\)[\s-]*)?(?:new )?(?:share )?[\s-]*for[\s-]*(?:each |every )?[\w()-]+", 200, 4)]


def pezzi(t):
    """Intervalli di testo attorno alle parole chiave, uniti."""
    I = []
    for schema, ampiezza, massimo in CHIAVI:
        for n, m in enumerate(re.finditer(schema, t, re.I)):
            if n >= massimo: break
            I.append((max(m.start() - ampiezza, 0), m.end() + ampiezza))
    U = []
    for a, b in sorted(I):
        if U and a <= U[-1][1]: U[-1][1] = max(U[-1][1], b)
        else: U.append([a, b])
    return " [...] ".join(t[a:b] for a, b in U)[:14000]


def uno(r):
    acc, file = r["id"].split(":", 1)
    if not re.search(r"\.(htm|html|txt)$", file, re.I): return dict(id=r["id"], testo=None, stato="non testo")
    x = get(f"https://www.sec.gov/Archives/edgar/data/{r['cik']}/{acc.replace('-', '')}/{file}")
    if x is None: return dict(id=r["id"], testo=None, stato="non scaricato")
    t = pulisci(x.text)
    return dict(id=r["id"], testo=pezzi(t), stato="ok", lungo=len(t), inizio=t[:1500])


def documenti():
    e = pd.read_csv(D / "risultati_ricerca.csv"); f = D / "documenti.jsonl.gz"; fatti = set()
    if f.exists():
        with gzip.open(f, "rt") as g:
            for x in g: y = json.loads(x); fatti.add(y["id"]) if y["stato"] != "non scaricato" else None
    da_fare = [r for r in e.to_dict("records") if r["id"] not in fatti]; t0 = time.time(); n = 0
    print("documenti", len(e), "da fare", len(da_fare), flush=True)
    with gzip.open(f, "at") as g, ThreadPoolExecutor(5) as p:
        for i in range(0, len(da_fare), 50):
            for o in p.map(uno, da_fare[i:i + 50]): g.write(json.dumps(o) + "\n"); n += 1
            if time.time() - t0 > 560: break
    print("fatti ora", n, "restano", len(da_fare) - n)


if __name__ == "__main__": {"cerca": cerca, "documenti": documenti}[sys.argv[1]]()
