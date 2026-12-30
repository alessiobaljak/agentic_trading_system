"""Prova 225: ricerca nel testo SEC (8-K) e scarico dei documenti. Nessun prezzo. Al massimo 1 richiesta ogni 2 secondi.
Uso: python3 -m stock.ricerca.prova_225.scarica cerca|documenti"""
import gzip, html, json, re, sys, time
from pathlib import Path
from urllib.parse import quote
import pandas as pd, requests

QUI = Path(__file__).resolve().parent
D = QUI.parent / "dati" / "p225"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FRASI = ["PDUFA goal date", "PDUFA target action date", "PDUFA action date", "PDUFA date"]
_ultimo = [0.0]


def get(url, params=None):
    for k in range(6):
        attesa = _ultimo[0] + 2.05 - time.time()
        if attesa > 0: time.sleep(attesa)
        _ultimo[0] = time.time()
        try: r = requests.get(url, headers=UA, params=params, timeout=(15, 60))
        except requests.RequestException: time.sleep(5 * (k + 1)); continue
        if r.status_code in (200, 404): return r
        time.sleep(90 if r.status_code in (403, 429) else 5 * (k + 1))
    return None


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
                    righe.setdefault(h["_id"], dict(id=h["_id"], data=s["file_date"], modulo=s.get("form"), tipo=s.get("file_type"),
                                                    cik=int(s["ciks"][0]), nome=(s.get("display_names") or [""])[0]))
                da += len(j["hits"])
                if not j["hits"] or da >= tot: break
            conti.append((q, anno, tot, da))
        print(q, len(righe), flush=True)
    d = pd.DataFrame(righe.values()).sort_values(["data", "id"])
    assert d.data.max() <= "2024-12-31"
    d.to_csv(D / "ricerca.csv", index=False)
    pd.DataFrame(conti, columns=["q", "anno", "totale", "letti"]).to_csv(QUI / "ricerca_conti.csv", index=False)
    c = pd.DataFrame(conti, columns=["q", "a", "t", "l"]); print("documenti", len(d), "dichiarati", c.t.sum(), "letti", c.l.sum())


def pulisci(testo):
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", testo)
    t = re.sub(r"(?i)</?(p|div|br|tr|table|li|h\d|td)\b[^>]*>", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    t = re.sub("[\u2010-\u2015\u2212]", "-", t)
    return re.sub(r"\s+", " ", t)


def url_di(r):
    acc, file = r["id"].split(":", 1)
    return f"https://www.sec.gov/Archives/edgar/data/{r['cik']}/{acc.replace('-', '')}/{file}"


def pezzi(t):
    """I tratti intorno a PDUFA / goal date / target action date: basta questo per leggere le date."""
    u = []
    for m in re.finditer(r"PDUFA|goal date|target action date|Prescription Drug User Fee", t, re.I):
        a, b = max(m.start() - 500, 0), m.end() + 500
        if u and a <= u[-1][1]: u[-1][1] = max(u[-1][1], b)
        else: u.append([a, b])
    return [t[a:b] for a, b in u][:25]


def documenti():
    e = pd.read_csv(D / "ricerca.csv"); f = D / "documenti.jsonl.gz"; fatti = set()
    if f.exists():
        with gzip.open(f, "rt") as g:
            for x in g:
                y = json.loads(x)
                if y["stato"] != "non scaricato": fatti.add(y["id"])
    da_fare = [r for r in e.to_dict("records") if r["id"] not in fatti]; t0 = time.time()
    print("documenti", len(e), "da fare", len(da_fare), flush=True)
    for i, r in enumerate(da_fare):
        if not re.search(r"\.(htm|html|txt)$", r["id"], re.I): o = dict(id=r["id"], stato="non testo")
        else:
            x = get(url_di(r))
            if x is None or x.status_code != 200: o = dict(id=r["id"], stato="non scaricato")
            else:
                t = pulisci(x.text); o = dict(id=r["id"], stato="ok", pezzi=pezzi(t), inizio=t[:1500])
        with gzip.open(f, "at") as g: g.write(json.dumps(o) + "\n")
        if i % 200 == 199: print(i + 1, round(time.time() - t0), flush=True)
    print("fatti", len(da_fare), "secondi", round(time.time() - t0))


if __name__ == "__main__": {"cerca": cerca, "documenti": documenti}[sys.argv[1]]()
