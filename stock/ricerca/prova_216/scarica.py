"""Prova 216: ricerca nel testo SEC e filtro dei documenti. Nessun prezzo. Uso: python3 -m stock.ricerca.prova_216.scarica cerca|documenti"""
import gzip, html, json, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
import pandas as pd, requests

QUI = Path(__file__).resolve().parent
D = QUI.parent / "dati" / "p216"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
_lucchetto = threading.Lock(); _ultimo = [0.0]
MODULI = "SC 13E3,DEF 14A,PRE 14A,8-K"
FRASI = ["odd lot", "reverse/forward", "holders of fewer than", "holder of fewer than", "holding fewer than", "holds fewer than",
         "own fewer than", "owns fewer than", "of fewer than", "holders of less than", "holding less than", "holds less than",
         "own less than", "owns less than", "with fewer than", "cashed out", "cash out"]


def get(url):
    """Al massimo 2 richieste al secondo in tutto, anche fra fili diversi."""
    for k in range(4):
        with _lucchetto:
            attesa = _ultimo[0] + 0.51 - time.time()
            if attesa > 0: time.sleep(attesa)
            _ultimo[0] = time.time()
        try:
            r = requests.get(url, headers=UA, timeout=(15, 40), stream=True)
            t0 = time.time(); corpo = bytearray()
            for pezzo in r.iter_content(65536):
                corpo += pezzo
                if time.time() - t0 > 90 or len(corpo) > 40_000_000: raise requests.RequestException("troppo lento o troppo grande")
            r._content = bytes(corpo)
        except (requests.RequestException, OSError): time.sleep(3 * (k + 1)); continue
        if r.status_code in (200, 404): return r
        time.sleep(60 if r.status_code in (403, 429) else 3 * (k + 1))
    return None


def cerca():
    righe, conti = {}, []
    giri = [(q, MODULI) for q in FRASI] + [(None, "SC 13E3")]
    for q, moduli in giri:
        testo = '"reverse stock split"' + (f' "{q}"' if q else "")
        for anno in range(2016, 2025):
            da = 0
            while True:
                url = ("https://efts.sec.gov/LATEST/search-index?q=%s&forms=%s&dateRange=custom&startdt=%d-01-01&enddt=%d-12-31&from=%d"
                       % (quote(testo), quote(moduli), anno, anno, da))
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
                    righe.setdefault(h["_id"], dict(id=h["_id"], data=s["file_date"], modulo=s.get("form"), tipo=s.get("file_type"),
                                                    cik=int(s["ciks"][0]), nome=(s.get("display_names") or [""])[0], frase=q or "tutti 13E3"))
                da += len(j["hits"])
                if not j["hits"] or da >= tot: break
            conti.append((testo, moduli, anno, tot, da))
        print(q, len(righe), flush=True)
    d = pd.DataFrame(righe.values()).sort_values(["data", "id"])
    assert d.data.max() <= "2024-12-31"
    d.to_csv(D / "ricerca.csv", index=False)
    pd.DataFrame(conti, columns=["q", "moduli", "anno", "totale", "letti"]).to_csv(QUI / "risultati" / "ricerca_conti.csv", index=False)
    c = pd.DataFrame(conti, columns=["q", "m", "a", "t", "l"]); print("documenti", len(d), "dichiarati", c.t.sum(), "letti", c.l.sum())


def pulisci(testo):
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", testo)
    t = re.sub(r"(?i)</?(p|div|br|tr|table|li|h\d|td)\b[^>]*>", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    t = re.sub("[\u2010-\u2015\u2212]", "-", t)
    return re.sub(r"\s+", " ", t)


N = r"(?:[\d,]{1,7}|one hundred|five hundred|one thousand|fifty|\[[^\]]{0,12}\])"
SOGLIA = re.compile(r"(?:fewer|less) than (?:[a-z\- ]{0,40}\()?(" + N + r")\)? ?(?:whole )?(?:pre-split )?shares", re.I)
PREZZO = re.compile(r"\$ ?\d[\d,]*\.?\d* (?:in cash )?(?:per|for each)(?:[ a-z\-]{0,30})share|cash (?:payment|consideration|amount)[^.]{0,80}\$ ?\d", re.I)
BORSA = re.compile(r"(?:New York Stock Exchange|NYSE|Nasdaq|NASDAQ|OTC ?(?:QB|QX|Bulletin|Markets|Pink)|Pink Sheets)")


def estrai(t):
    soglie = []
    for m in SOGLIA.finditer(t):
        n = m.group(1).replace(",", "").lower()
        if n in ("1", "one") or n == "0": continue
        soglie.append((m.start(), m.end(), n))
    if not soglie: return None
    prezzi = [m for m in PREZZO.finditer(t)]
    if not prezzi: return None
    pezzi = []
    for a, b, _ in soglie[:4]: pezzi.append((max(a - 400, 0), b + 400))
    for m in prezzi[:5]: pezzi.append((max(m.start() - 300, 0), m.end() + 300))
    u = []
    for a, b in sorted(pezzi):
        if u and a <= u[-1][1]: u[-1][1] = max(u[-1][1], b)
        else: u.append([a, b])
    borse = [t[max(m.start() - 150, 0): m.end() + 80] for m in list(BORSA.finditer(t))[:4]]
    vicini = [s for s in soglie if any(abs(p.start() - s[0]) < 1500 for p in prezzi)]
    return dict(soglie=sorted({s[2] for s in soglie})[:8], vicini=len(vicini), pezzi=" [...] ".join(t[a:b] for a, b in u)[:7000],
                borse=" || ".join(borse), inizio=t[:1200], lungo=len(t))


def url_di(r):
    acc, file = r["id"].split(":", 1)
    return f"https://www.sec.gov/Archives/edgar/data/{r['cik']}/{acc.replace('-', '')}/{file}"


def uno(r):
    if not re.search(r"\.(htm|html|txt)$", r["id"], re.I): return dict(id=r["id"], stato="non testo")
    x = get(url_di(r))
    if x is None or x.status_code != 200: return dict(id=r["id"], stato="non scaricato")
    e = estrai(pulisci(x.text))
    return dict(id=r["id"], stato="ok" if e else "senza soglia", **(e or {}))


def documenti():
    e = pd.read_csv(D / "ricerca.csv"); f = D / "documenti.jsonl.gz"; fatti = set()
    if f.exists():
        with gzip.open(f, "rt") as g:
            for x in g:
                y = json.loads(x)
                if y["stato"] != "non scaricato": fatti.add(y["id"])
    da_fare = [r for r in e.to_dict("records") if r["id"] not in fatti]; t0 = time.time(); n = 0
    print("documenti", len(e), "da fare", len(da_fare), flush=True)
    with ThreadPoolExecutor(4) as p:
        for i in range(0, len(da_fare), 100):
            out = list(p.map(uno, da_fare[i:i + 100]))
            with gzip.open(f, "at") as g:
                for o in out: g.write(json.dumps(o) + "\n")
            n += len(out)
            if n % 500 == 0: print(n, round(time.time() - t0), flush=True)
    print("fatti", n, "secondi", round(time.time() - t0))


if __name__ == "__main__": {"cerca": cerca, "documenti": documenti}[sys.argv[1]]()
