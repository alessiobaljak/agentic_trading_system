"""Prova 210: scarica i documenti SEC delle offerte 2006-2015 in stock/ricerca/dati/p210/ (al massimo 2 richieste al secondo).
Uso, dalla radice: python3 -m stock.ricerca.prova_210.scarica indice"""
import html, json, re, sys, time
from pathlib import Path
import requests

D = Path(__file__).resolve().parents[1] / "dati" / "p210"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
# nome: (CIK della madre, simbolo madre, simbolo ricevuto, da, a)
OFFERTE = {"MCD": (63908, "MCD", "CMG", "2006-08-01", "2006-11-30"), "HAL": (45012, "HAL", "KBR", "2007-02-01", "2007-05-30"),
           "MET": (1099219, "MET", "RGA", "2008-07-01", "2008-10-30"), "PG": (80424, "PG", "SJM", "2008-09-01", "2008-12-30"),
           "PFE": (78003, "PFE", "ZTS", "2013-05-01", "2013-07-30"), "DHR": (313616, "DHR", "NTCT", "2015-05-01", "2015-08-30"),
           "GE": (40545, "GE", "SYF", "2015-09-01", "2015-12-30"), "WY": (106535, "WY", "TPH", "2014-05-01", "2014-08-30")}

# 2016-2024: le 13 di prova_143/scambi.csv (stessi documenti)
import csv as _csv
for _r in _csv.DictReader(open(Path(__file__).resolve().parents[1] / "prova_143" / "scambi.csv")):
    _d = __import__("datetime").date.fromisoformat
    OFFERTE[_r["simbolo_madre"] + _r["data"][2:4]] = (int(_r["cik"]), _r["simbolo_madre"], _r["simbolo_ricevuto"], _r["data"],
                                                      str(_d(_r["scadenza"]) + __import__("datetime").timedelta(days=30)))


def get(url, **k):
    for t in range(4):
        time.sleep(0.6)
        r = requests.get(url, headers=UA, timeout=60, **k)
        if r.status_code == 200:
            return r
        time.sleep(3)
    r.raise_for_status()


def testo(h):
    h = re.sub(r"(?is)<(script|style).*?</\1>", " ", h)
    h = re.sub(r"(?i)</(p|div|tr|h\d|table)>|<br[^>]*>", "\n", h)
    h = html.unescape(re.sub(r"<[^>]+>", " ", h)).replace("\xa0", " ")
    h = re.sub(r"[ \t\r]+", " ", h)
    return re.sub(r"\n\s*\n+", "\n", h)


def indice():
    out = {}
    for n, (cik, _, _, da, a) in OFFERTE.items():
        u = ("https://efts.sec.gov/LATEST/search-index?q=%22odd-lot%22&forms=SC%20TO-I"
             f"&ciks={cik:010d}&dateRange=custom&startdt={da}&enddt={a}")
        hits = get(u).json()["hits"]["hits"]
        out[n] = sorted([{"id": h["_id"], "data": h["_source"]["file_date"], "tipo": h["_source"].get("file_type"),
                          "forma": h["_source"].get("form"), "adsh": h["_source"]["adsh"]} for h in hits], key=lambda x: (x["data"], x["id"]))
        print(n, len(hits), [(x["data"], x["forma"], x["tipo"]) for x in out[n]][:6])
    (D / "indice.json").write_text(json.dumps(out, indent=1))


def documento(cik, adsh, nome):
    f = D / "sec" / f"{cik}_{adsh}_{nome}.txt"
    if f.exists():
        return f.read_text()
    r = get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}/{nome}")
    t = testo(r.text)
    f.write_text(t)
    return t


if __name__ == "__main__" and sys.argv[1] == "indice":
    indice()


def filing():
    """Elenco di tutti i moduli SC TO-I e modifiche di ogni offerta (EDGAR, browse)."""
    fatti = D / "filing.json"
    out = json.loads(fatti.read_text()) if fatti.exists() else {}
    for n, (cik, _, _, da, a) in OFFERTE.items():
        if n in out:
            continue
        u = (f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik:010d}&type=SC+TO-I&dateb={a.replace('-', '')}"
             "&owner=include&count=100&output=atom")
        t = get(u).text
        righe = []
        for e in re.findall(r"(?s)<entry>(.*?)</entry>", t):
            g = lambda k: (re.search(rf"<{k}>(.*?)</{k}>", e) or [None, ""])[1]
            if g("filing-date") >= da:
                righe.append({"data": g("filing-date"), "tipo": g("filing-type"), "adsh": g("accession-number"), "href": g("filing-href")})
        for r in righe:
            pag = get(r["href"]).text
            docs = []
            for tr in re.findall(r"(?s)<tr[^>]*>(.*?)</tr>", pag):
                c = re.findall(r"(?s)<td[^>]*>(.*?)</td>", tr)
                m = re.search(r'href="(/Archives/[^"]+)"', tr)
                if len(c) >= 5 and m:
                    docs.append({"nome": m.group(1).split("/")[-1], "tipo": testo(c[3]).strip(), "byte": testo(c[4]).strip()})
            r["docs"] = docs
        out[n] = sorted(righe, key=lambda x: (x["data"], x["adsh"]))
        print(n, len(righe), righe and (out[n][0]["data"], out[n][-1]["data"]))
    (D / "filing.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__" and sys.argv[1] == "filing":
    filing()


def documenti(quali):
    d = json.loads((D / "filing.json").read_text())
    for n in quali:
        cik = OFFERTE[n][0]
        for r in d[n]:
            for x in r["docs"]:
                if x["nome"].endswith((".htm", ".html")) or (x["nome"].endswith(".txt") and len(r["docs"]) < 2):
                    f = D / "sec" / f"{n}_{r['data']}_{r['adsh'][-6:]}_{x['nome'].rsplit('.', 1)[0]}.txt"
                    if not f.exists():
                        u = f"https://www.sec.gov/Archives/edgar/data/{cik}/{r['adsh'].replace('-', '')}/{x['nome']}"
                        f.write_text(testo(get(u).text))
        print(n, "fatto")


if __name__ == "__main__" and sys.argv[1] == "documenti":
    documenti(sys.argv[2:])


def elenco(cik, tipo, prima):
    u = (f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type={tipo}&dateb={prima}&owner=include&count=40&output=atom")
    t = get(u).text
    nome = (re.search(r"<conformed-name>(.*?)</conformed-name>", t) or [None, "?"])[1]
    out = []
    for e in re.findall(r"(?s)<entry>(.*?)</entry>", t):
        g = lambda k: (re.search(rf"<{k}>(.*?)</{k}>", e) or [None, ""])[1]
        out.append((g("filing-date"), g("filing-type"), g("filing-href")))
    return nome, out


if __name__ == "__main__" and sys.argv[1] == "prospetti":
    for n, cik, a in [("MCD", 1058090, "20061101"), ("HAL", 1357615, "20070501"), ("MET", 898174, "20081001"), ("PG", "0000091388", "20081201"),
                      ("PG", 80424, "20081201"), ("PFE", 1555280, "20130701"), ("DHR", 1078075, "20150801"), ("GE", 1601712, "20151201"), ("WY", 1561680, "20140801")]:
        for tipo in ("424B", "S-4"):
            nome, out = elenco(cik, tipo, a)
            print(n, nome, tipo, [(d, t, h.split("/")[-1][:-10], h.split("/")[-3]) for d, t, h in out[:4]])


def filing_docs(n, cik, acc):
    """Scarica i documenti htm (non grafici) di un modulo come testo."""
    pag = get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{acc}-index.htm").text
    for tr in re.findall(r"(?s)<tr[^>]*>(.*?)</tr>", pag):
        c = re.findall(r"(?s)<td[^>]*>(.*?)</td>", tr)
        m = re.search(r'href="(/Archives/[^"]+\.html?)"', tr) or re.search(r'href="(/Archives/[^"]+\.txt)"', tr)
        if len(c) >= 5 and m:
            tipo = testo(c[3]).strip()
            if tipo.startswith(("424", "S-4", "EX-99", "SC TO")) or (c[0].strip() == "1"):
                nome = m.group(1).split("/")[-1]
                f = D / "sec" / f"{n}_P_{acc[-6:]}_{nome.rsplit('.', 1)[0]}.txt"
                if not f.exists():
                    f.write_text(testo(get("https://www.sec.gov" + m.group(1)).text))
                print(n, tipo, nome, f.stat().st_size)


if __name__ == "__main__" and sys.argv[1] == "uno":
    filing_docs(sys.argv[2], sys.argv[3], sys.argv[4])
