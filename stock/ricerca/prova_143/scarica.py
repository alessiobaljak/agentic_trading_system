"""Prova 143, scarico da EDGAR (documenti immutabili, datati dalla loro ora di accettazione).
Passi: indice (form.idx per trimestre, SC TO-I e SC TO-I/A) | originali | modifiche CIK... 
Uso: python3 scarica.py indice|originali|modifiche [--chiuso]
Intestazione generica, al massimo 7 richieste al secondo. Salva il testo senza HTML in dati/ (o dati_chiuso/)."""
from __future__ import annotations
import csv, gzip, html, json, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

QUI = Path(__file__).resolve().parent
UA = {"User-Agent": "ricerca-azioni contatto@example.com", "Accept-Encoding": "gzip, deflate"}
BASE = "https://www.sec.gov/Archives/"
INTERVALLO = 1 / 7
_lock = threading.Lock(); _prossima = [0.0]
_locale = threading.local()


def cartella(chiuso):
    d = QUI / ("dati_chiuso" if chiuso else "dati")
    (d / "testi").mkdir(parents=True, exist_ok=True)
    return d


def prendi(url):
    if not hasattr(_locale, "s"):
        _locale.s = requests.Session(); _locale.s.headers.update(UA)
    for t in range(6):
        with _lock:
            att = _prossima[0] - time.time()
            if att > 0:
                time.sleep(att)
            _prossima[0] = time.time() + INTERVALLO
        try:
            r = _locale.s.get(url, timeout=120)
        except requests.RequestException:
            time.sleep(10); continue
        if r.status_code == 200:
            return r.content
        if r.status_code == 404:
            return None
        time.sleep(30 if r.status_code in (403, 429) else 5)
    raise RuntimeError("troppi tentativi " + url)


def indice(chiuso=False):
    d = cartella(chiuso)
    anni = (2025, 2026) if chiuso else range(2016, 2025)
    righe = {}
    for a in anni:
        for q in (1, 2, 3, 4):
            c = prendi(f"{BASE}edgar/full-index/{a}/QTR{q}/form.idx")
            if c is None:
                continue
            for l in c.decode("latin-1").splitlines():
                m = re.match(r"^(SC TO-I(?:/A)?)\s{2,}(.+?)\s{2,}(\d+)\s+(\d{4}-\d\d-\d\d)\s+(edgar/\S+\.txt)", l)
                if m:
                    f, nome, cik, data, path = m.groups()
                    if chiuso and data > "2026-12-11":
                        continue
                    righe[(path.split("/")[-1], cik)] = (f, nome, cik, data, path)
    with (d / "indice.csv").open("w", newline="") as h:
        w = csv.writer(h); w.writerow(["modulo", "nome", "cik", "data", "percorso"])
        w.writerows(sorted(righe.values(), key=lambda r: (r[3], r[4])))
    print("righe indice", len(righe), "originali", sum(r[0] == "SC TO-I" for r in righe.values()))


def pulisci(t):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", t)
    t = re.sub(r"(?i)</(p|div|tr|h\d|table)>|<br\s*/?>", "\n", t)
    t = re.sub(r"<[^>]{0,2000}>", " ", t)
    t = html.unescape(t).replace("\xa0", " ").replace("\u200b", "")
    t = re.sub(r"[\u2018\u2019]", "'", t); t = re.sub(r"[\u201c\u201d]", '"', t)
    t = re.sub(r"[ \t\r\f]+", " ", t)
    return re.sub(r"\n[ \n]*", "\n", t)


def scarica_uno(d, path):
    nome = path.split("/")[-1][:-4]
    f = d / "testi" / f"{nome}.json.gz"
    if f.exists():
        return
    c = prendi(BASE + path)
    if c is None:
        return
    s = c.decode("utf-8", "replace")
    acc = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", s)
    docs = []
    for blocco in re.findall(r"(?s)<DOCUMENT>(.*?)</DOCUMENT>", s):
        tipo = re.search(r"<TYPE>([^\n<]*)", blocco)
        tipo = tipo.group(1).strip() if tipo else ""
        if tipo.startswith(("GRAPHIC", "ZIP", "EXCEL", "XML", "EX-101", "JSON", "EX-FILING")):
            continue
        testo = re.search(r"(?s)<TEXT>(.*)</TEXT>", blocco)
        if not testo or testo.group(1).lstrip().startswith(("begin 644", "<PDF>")):
            continue
        docs.append([tipo, pulisci(testo.group(1)[:4_000_000])[:700_000]])
    tmp = f.with_suffix(".tmp")
    with gzip.open(tmp, "wt") as h:
        json.dump({"accettato": acc.group(1) if acc else None, "documenti": docs}, h)
    tmp.rename(f)


def leggi_indice(d):
    with (d / "indice.csv").open() as h:
        return list(csv.DictReader(h))


def scarica(percorsi, d):
    percorsi = sorted(set(percorsi))
    errori = []
    def uno(p):
        try:
            scarica_uno(d, p)
        except Exception as e:  # registrato e riprovato al lancio dopo
            errori.append((p, str(e)[:200]))
    with ThreadPoolExecutor(8) as ex:
        for i, _ in enumerate(ex.map(uno, percorsi)):
            if i % 500 == 0:
                print(i, len(percorsi), len(errori), flush=True)
    print("fatto", len(percorsi), "errori", len(errori), errori[:3])


if __name__ == "__main__":
    chiuso = "--chiuso" in sys.argv
    d = cartella(chiuso)
    passo = sys.argv[1]
    if passo == "indice":
        indice(chiuso)
    elif passo == "originali":
        scarica([r["percorso"] for r in leggi_indice(d) if r["modulo"] == "SC TO-I"], d)
    elif passo == "modifiche":
        # solo le modifiche delle società con un'offerta candidata (dati/candidati_cik.json, scritto da leggi.py)
        ciks = set(json.loads((d / "candidati_cik.json").read_text()))
        scarica([r["percorso"] for r in leggi_indice(d) if r["modulo"] == "SC TO-I/A" and r["cik"] in ciks], d)
