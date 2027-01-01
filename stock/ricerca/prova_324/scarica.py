"""Prova 324, scarico dalla SEC (fino al 31/12/2024), riprende da dove era. Al massimo una richiesta ogni 1,1 secondi.
  python3 -m stock.ricerca.prova_324.scarica cerca    -> dati/p324/cerca.csv     (ricerca a testo intero: fascicoli S-1 e S-3 con la frase)
  python3 -m stock.ricerca.prova_324.scarica depositi -> dati/p324/depositi.csv  (EFFECT e S-1/S-3 di quei fascicoli, solo società con prezzi) e societa.csv
"""
import csv, json, re, sys, time
from html import unescape
from pathlib import Path
import pandas as pd, requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_324")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p324")
DATI = D.parent
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FRASI = ['"will not receive any proceeds"', '"will not receive any of the proceeds"']
FINE_UTC = "2025-01-01T05:00:00"
_ultima = [0.0]
S = requests.Session()


def chiedi(url, **kw):
    for tentativo in range(6):
        time.sleep(max(0.0, _ultima[0] + 1.1 - time.time())); _ultima[0] = time.time()
        try:
            r = S.get(url, headers=UA, timeout=60, **kw)
        except requests.RequestException as e:
            print("errore di rete", type(e).__name__, flush=True); time.sleep(20 * (tentativo + 1)); continue
        if r.status_code in (200, 404): return r
        print("stato", r.status_code, url[:90], flush=True); time.sleep((120 if r.status_code in (403, 429) else 10) * (tentativo + 1))
    return None


def cerca():
    fatti = D / "cerca_fatti.txt"; gia = set(fatti.read_text().split()) if fatti.exists() else set()
    trimestri = pd.period_range("2015Q1", "2024Q4", freq="Q")
    for q in trimestri:
        for modulo in ("S-1", "S-3"):
            for k, frase in enumerate(FRASI):
                chiave = f"{q}|{modulo}|{k}"
                if chiave in gia: continue
                righe, da, ok = [], 0, True
                while True:
                    r = chiedi("https://efts.sec.gov/LATEST/search-index", params={"q": frase, "forms": modulo, "startdt": str(q.start_time.date()), "enddt": str(q.end_time.date()), "from": da})
                    if r is None or r.status_code != 200: ok = False; break
                    h = r.json()["hits"]; tot = h["total"]["value"]
                    for x in h["hits"]:
                        s = x["_source"]
                        for fn in s.get("file_num") or []:
                            righe.append((chiave, int(s["ciks"][0]), fn, s["form"], s["file_date"], tot))
                    da += len(h["hits"])
                    if not h["hits"] or da >= min(tot, 9900): break
                if ok:
                    with open(D / "cerca.csv", "a", newline="") as f: csv.writer(f).writerows(righe)
                    with open(fatti, "a") as f: f.write(chiave + "\n")
                    print(chiave, len(righe), flush=True)
    print("FINITO cerca", flush=True)


def depositi():
    c = pd.read_csv(D / "cerca.csv", names=["chiave", "cik", "file_num", "form", "data", "tot"])
    c = c[c.file_num.str.startswith("333-")]
    legati = set(pd.read_parquet(DATI / "legame_tutte.parquet").cik.dropna().astype(int))
    per = {k: set(v) for k, v in c[c.cik.isin(legati)].groupby("cik").file_num}
    fatti = D / "depositi_fatti.txt"; gia = {int(x) for x in fatti.read_text().split()} if fatti.exists() else set()
    print("società candidate", c.cik.nunique(), "con prezzi", len(per), "da fare", len(set(per) - gia), flush=True)
    for n, cik in enumerate(sorted(set(per) - gia)):
        r = chiedi(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
        if r is None: continue
        righe, soc, ok = [], None, True
        if r.status_code == 200:
            j = r.json(); soc = (cik, j.get("name") or "", str(j.get("sic") or ""))
            blocchi = [j["filings"]["recent"]]
            for f in j["filings"]["files"]:
                if f["filingTo"] >= "2014-01-01" and f["filingFrom"] <= "2024-12-31":
                    p = chiedi("https://data.sec.gov/submissions/" + f["name"])
                    if p is None or p.status_code != 200: ok = False; break
                    blocchi.append(p.json())
            for b in blocchi:
                for acc, form, fn, t, fd, doc in zip(b["accessionNumber"], b["form"], b["fileNumber"], b["acceptanceDateTime"], b["filingDate"], b["primaryDocument"]):
                    if fn in per[cik] and t[:19] < FINE_UTC and (form == "EFFECT" or form in ("S-1", "S-1/A", "S-3", "S-3/A", "S-3ASR", "POS AM")):
                        righe.append((cik, fn, form, acc, t[:19], fd, doc))
        if not ok: continue
        with open(D / "depositi.csv", "a", newline="") as f: csv.writer(f).writerows(righe)
        if soc:
            with open(D / "societa.csv", "a", newline="") as f: csv.writer(f).writerow(soc)
        with open(fatti, "a") as f: f.write(f"{cik}\n")
        if n % 250 == 0: print(n, cik, flush=True)
    print("FINITO depositi", flush=True)


def testo(html):
    """Testo visibile di un documento, spazi ridotti."""
    h = re.sub(r"(?is)<ix:header>.*?(</ix:header>|$)", " ", html)
    h = re.sub(r"(?is)<(style|script|head)\b.*?</\1>", " ", h)
    h = re.sub(r"(?i)</(p|div|tr|td|h\d)>|<br\s*/?>", " ", h); h = re.sub(r"<[^>]*>?", "", h)
    h = unescape(h).replace("\xa0", " ").replace("\u200b", "")
    return re.sub(r"\s+", " ", h).strip()


def copertina(url):
    """Primi caratteri del documento: si legge a pezzi e ci si ferma quando bastano."""
    r = chiedi(url, stream=True)
    if r is None or r.status_code != 200: return None
    grezzo = b""; t = ""
    try:
        for pezzo in r.iter_content(1 << 17):
            grezzo += pezzo; t = testo(grezzo.decode("utf-8", "ignore"))
            if len(t) > 14000 or len(grezzo) > 6_000_000: break
    except requests.RequestException:
        return None
    finally:
        r.close()
    return t[:12000]


def copertine():
    from stock.ricerca.prova_324.comune import candidati
    C, _, n = candidati(); print(json.dumps(n), flush=True)
    F = D / "copertine.jsonl"; gia = {json.loads(x)["fn"] for x in open(F)} if F.exists() else set()
    for k, r in enumerate(C.itertuples()):
        if r.fn in gia: continue
        scelto, errore = None, False
        for acc, doc in r.depositi[:4]:
            if not doc: continue
            t = copertina(f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{acc.replace('-', '')}/{doc}")
            if t is None: errore = True; break
            buono = len(t) >= 4000 and "prospectus" in t[:8000].lower()
            if scelto is None or buono: scelto = (acc, doc, t)
            if buono: break
        if errore: continue
        with open(F, "a") as f: f.write(json.dumps(dict(fn=r.fn, cik=int(r.cik), acc=scelto[0] if scelto else "", doc=scelto[1] if scelto else "", testo=scelto[2] if scelto else "")) + "\n")
        if k % 200 == 0: print("copertine", k, len(C), flush=True)
    print("FINITO copertine", flush=True)


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    for passo in sys.argv[1:]: {"cerca": cerca, "depositi": depositi, "copertine": copertine}[passo]()
