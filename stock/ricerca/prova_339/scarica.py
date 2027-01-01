"""Prova 339: scarica dalla SEC (una richiesta ogni 2 secondi) l'elenco dei depositi che contengono le frasi fissate (2016-2024), i testi e le pagine indice dei 13D. Si può interrompere e riprendere.
python3 -m stock.ricerca.prova_339.scarica"""
import gzip, html, json, re, time, urllib.parse, urllib.request
from pathlib import Path

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p339")
TESTI, INDICI, ELENCO, DIARIO = D / "testi", D / "indici", D / "elenco.jsonl", D / "diario.log"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FRASI = ['"non-binding proposal"', '"unsolicited proposal"', '"non-binding offer"']
MODULI = ["8-K", "SC 13D,SC 13D/A"]
_ultima = [0.0]


def diario(x):
    with open(DIARIO, "a") as f: f.write(time.strftime("%H:%M:%S ") + x + "\n")


def leggi(url, prove=6):
    for k in range(prove):
        time.sleep(max(0, 2.0 - (time.time() - _ultima[0]))); _ultima[0] = time.time()
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
        except urllib.error.HTTPError as e:
            diario(f"errore {e.code} {url}")
            if e.code == 404: return None
            if e.code in (403, 429): time.sleep(600)
            else: time.sleep(5 * (k + 1))
        except Exception as e:
            diario(f"errore {e} {url}"); time.sleep(5 * (k + 1))
    return None


def paragrafi(grezzo):
    t = grezzo.decode("utf-8", "replace")
    if re.search(r"<(html|div|p|font|table)\b", t[:200000], re.I):
        t = re.sub(r"\s+", " ", t)
        t = re.sub(r"(?i)</?(p|div|br|tr|li|h\d|table|ul|ol|blockquote|center|hr)\b[^>]*>", "\n", t)
        t = re.sub(r"<[^>]*>", "", t)
    else:
        t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"(?<!\n)\n(?!\s*\n)", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    return [p for p in (re.sub(r"[ \t\r]+", " ", x).strip() for x in t.split("\n")) if p]


def elenco():
    fatti = set()
    if ELENCO.exists():
        for r in open(ELENCO): j = json.loads(r); fatti.add(j["chiave"])
    for anno in range(2016, 2025):
        for frase in FRASI:
            for moduli in MODULI:
                chiave = f"{anno}|{frase}|{moduli}"
                if chiave in fatti: continue
                da, colpi, tot = 0, [], None
                while True:
                    p = {"q": frase + ' "per share" acquire', "forms": moduli, "dateRange": "custom", "startdt": f"{anno}-01-01", "enddt": f"{anno}-12-31", "from": da}
                    b = leggi("https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(p))
                    if b is None: diario("ricerca fallita " + chiave); return False
                    j = json.loads(b); tot = j["hits"]["total"]["value"]; h = j["hits"]["hits"]
                    colpi += [dict(id=x["_id"], **{k: x["_source"].get(k) for k in ("adsh", "file_date", "ciks", "display_names", "form", "items", "file_type")}) for x in h]
                    da += len(h)
                    if not h or da >= tot: break
                with open(ELENCO, "a") as f: f.write(json.dumps(dict(chiave=chiave, totale=tot, colpi=colpi)) + "\n")
                diario(f"elenco {chiave} {len(colpi)}/{tot}")
    return True


def colpi():
    v = {}
    for r in open(ELENCO):
        j = json.loads(r)
        for c in j["colpi"]: v.setdefault(c["id"], c)
    return list(v.values())


def testi():
    TESTI.mkdir(exist_ok=True); INDICI.mkdir(exist_ok=True); C = colpi(); diario(f"documenti {len(C)}")
    for i, c in enumerate(C):
        adsh, nome = c["id"].split(":", 1); breve = adsh.replace("-", "")
        f = TESTI / f"{adsh}__{nome}.gz"
        if not f.exists():
            for cik in c["ciks"]:
                b = leggi(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{breve}/{urllib.parse.quote(nome)}")
                if b is not None:
                    with gzip.open(f, "wt") as g: g.write("\n".join(paragrafi(b)))
                    break
        f = INDICI / f"{adsh}.htm.gz"
        if "13D" in (c["form"] or "") and not f.exists():
            b = leggi(f"https://www.sec.gov/Archives/edgar/data/{int(c['ciks'][0])}/{breve}/{adsh}-index.htm")
            if b is not None:
                with gzip.open(f, "wb") as g: g.write(b)
        if i % 100 == 0: diario(f"testi {i}/{len(C)}")
    diario("FINE")


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    if elenco(): testi()
