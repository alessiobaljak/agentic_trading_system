"""Prova 318: scarico dalla SEC (una richiesta ogni 2 secondi, nome generico). Nessun prezzo, nessun rendimento. Solo depositi fino al 31/12/2024.
Passi (ognuno riprende da dove era):
  cerca      ricerca a testo pieno, 8-K, le cinque frasi, 2014-2024 -> ricerca.parquet
  eventi     primo deposito di quella societa' con una frase dopo almeno 365 giorni senza -> primi.parquet
  societa    submissions: ora di accettazione, settore, nome -> societa.parquet, ore.parquet
  testi      documenti trovati dei primi depositi: paragrafi con la frase -> testi.jsonl
Uso: python3 -m stock.ricerca.prova_318.scarica <passo>"""
import html, json, re, sys, time
from pathlib import Path
import pandas as pd
import requests

QUI = Path(__file__).resolve().parent
RIC = QUI.parent
D = RIC / "dati" / "p318"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
S = requests.Session(); S.headers.update(UA)
_ultimo = [0.0]
FRASI = ["explore strategic alternatives", "exploring strategic alternatives", "evaluate strategic alternatives", "evaluating strategic alternatives",
         "review of strategic alternatives"]
RX_FRASE = re.compile(r"explor(?:e|ing)\s+strategic\s+alternatives|evaluat(?:e|ing)\s+strategic\s+alternatives|review\s+of\s+strategic\s+alternatives", re.I)


def sec(url):
    for k in range(8):
        time.sleep(max(0.0, _ultimo[0] + 2.0 - time.time())); _ultimo[0] = time.time()
        try:
            r = S.get(url, timeout=90)
        except requests.RequestException:
            time.sleep(15); continue
        if r.status_code == 200:
            return r
        if r.status_code == 404:
            return None
        print("SEC", r.status_code, "attendo", flush=True); time.sleep(30 * (k + 1))
    raise RuntimeError("SEC rifiuta " + url)


def trova(q, a, b, extra=""):
    """Tutti i risultati di una frase fra due date (moduli 8-K e allegati)."""
    n, R = 0, []
    while True:
        u = (f"https://efts.sec.gov/LATEST/search-index?q=%22{q.replace(' ', '+')}%22&forms=8-K&dateRange=custom&startdt={a}&enddt={b}{extra}" + (f"&from={n}" if n else ""))
        h = sec(u).json()["hits"]
        assert h["total"]["value"] < 10000, "troppi risultati"
        for x in h["hits"]:
            s = x["_source"]
            for c, nome in zip(s["ciks"], s.get("display_names") or [""] * len(s["ciks"])):
                R.append(dict(frase=q, cik=int(c), nome=nome, data=s["file_date"], adsh=s["adsh"], file=x["_id"].split(":", 1)[1], tipo=s.get("file_type") or "",
                              forma=s.get("form") or "", voci=",".join(s.get("items") or []), sic=",".join(s.get("sics") or [])))
        n += len(h["hits"])
        if not h["hits"] or n >= h["total"]["value"]:
            return R


def cerca():
    R = []
    for q in FRASI:
        for anno in range(2014, 2025):
            R += trova(q, f"{anno}-01-01", f"{anno}-12-31")
            print(q, anno, len(R), flush=True)
    d = pd.DataFrame(R).drop_duplicates(["cik", "adsh", "file", "frase"])
    assert d.data.max() <= "2024-12-31"
    d.to_parquet(D / "ricerca.parquet", index=False)
    print("righe", len(d), "depositi", d.adsh.nunique(), "societa'", d.cik.nunique())


def eventi():
    d = pd.read_parquet(D / "ricerca.parquet")
    d["data"] = pd.to_datetime(d.data)
    g = d.groupby(["cik", "data"], as_index=False).agg(adsh=("adsh", "first"), voci=("voci", lambda s: ",".join(sorted({v for x in s for v in x.split(",") if v}))), nome=("nome", "first"))
    g = g.sort_values(["cik", "data"])
    prima = g.groupby("cik").data.shift(1)
    g = g[(prima.isna() | ((g.data - prima).dt.days >= 365)) & (g.data >= "2015-12-01")]
    L = pd.read_parquet(RIC / "dati" / "legame_tutte.parquet")
    g["ha_prezzi"] = g.cik.isin(set(L.cik))
    g.to_parquet(D / "primi.parquet", index=False)
    print("primi depositi", len(g), "con serie di prezzi", int(g.ha_prezzi.sum()), "societa'", g[g.ha_prezzi].cik.nunique())


def societa():
    g = pd.read_parquet(D / "primi.parquet"); g = g[g.ha_prezzi]
    f = D / "societa.jsonl"
    fatte = {json.loads(x)["cik"] for x in f.read_text().splitlines()} if f.exists() else set()
    for i, (cik, x) in enumerate(g.groupby("cik")):
        if cik in fatte:
            continue
        r = sec(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
        rec = dict(cik=int(cik), sic="", nome="", ore={})
        if r is not None:
            j = r.json(); rec["sic"], rec["nome"] = j.get("sic", ""), j.get("name", "")
            voluti = set(x.adsh)
            def prendi(t):
                for a, o in zip(t["accessionNumber"], t["acceptanceDateTime"]):
                    if a in voluti:
                        rec["ore"][a] = o
            prendi(j["filings"]["recent"])
            for fl in j["filings"].get("files", []):
                if voluti - set(rec["ore"]) and any(fl["filingFrom"] <= str(q.date()) <= fl["filingTo"] for q in x.data):
                    prendi(sec("https://data.sec.gov/submissions/" + fl["name"]).json())
        with f.open("a") as h:
            h.write(json.dumps(rec) + "\n")
        if i % 200 == 0:
            print(i, flush=True)
    print("societa' fatte")


def paragrafi(testo):
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", testo)
    t = re.sub(r"[\r\n\t]+", " ", t)
    t = re.sub(r"(?i)</(p|div|tr|li|h\d|table)>|<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</td>", " ", t)
    t = re.sub(r"<[^>]*>", "", t)
    t = html.unescape(t).replace("\xa0", " ")
    return [p for p in (re.sub(r"[ \t\u2000-\u200b]+", " ", p).strip() for p in t.split("\n")) if p]


def leggi_documento(testo):
    P = paragrafi(testo)
    con = [p[:6000] for p in P if RX_FRASE.search(p)]
    spezzata = False
    if not con:                                               # paragrafi spezzati riga per riga: finestra di testo intorno alla frase
        tutto = " ".join(P)
        for m in RX_FRASE.finditer(tutto):
            con.append(tutto[max(0, m.start() - 600): m.end() + 600]); spezzata = True
    tutto = " ".join(P).lower()
    return con[:20], spezzata, bool(re.search(r"merger agreement|definitive agreement", tutto))


def testi():
    g = pd.read_parquet(D / "primi.parquet"); g = g[g.ha_prezzi]
    d = pd.read_parquet(D / "ricerca.parquet"); d["data"] = pd.to_datetime(d.data)
    f = D / "testi.jsonl"
    fatti = {(x["cik"], x["data"]) for x in map(json.loads, f.read_text().splitlines())} if f.exists() else set()
    d = d.drop_duplicates(["cik", "data", "adsh", "file"])
    mappa = {k: x for k, x in d.groupby(["cik", "data"])}
    for i, r in enumerate(g.itertuples()):
        if (r.cik, str(r.data.date())) in fatti:
            continue
        x = mappa[(r.cik, r.data)]
        rec = dict(cik=int(r.cik), data=str(r.data.date()), documenti=[], principale_accordo=None)
        base = lambda a: f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{a.replace('-', '')}/"
        for y in x.itertuples():
            q = sec(base(y.adsh) + y.file)
            if q is None or y.file.lower().endswith(".pdf"):
                rec["documenti"].append(dict(file=y.file, tipo=y.tipo, errore="mancante o pdf")); continue
            con, spez, acc = leggi_documento(q.text)
            principale = y.tipo.upper().startswith("8-K")
            if principale:
                rec["principale_accordo"] = bool(rec["principale_accordo"]) or acc
            rec["documenti"].append(dict(file=y.file, tipo=y.tipo, par=con, spezzata=spez))
        if "1.01" in r.voci.split(",") and rec["principale_accordo"] is None:     # serve il testo principale e non era fra i trovati
            j = sec(base(r.adsh) + "index.json")
            nomi = [z["name"] for z in j.json()["directory"]["item"]] if j is not None else []
            gia = {y.file for y in x.itertuples()}
            cand = [n for n in nomi if n.lower().endswith((".htm", ".html")) and "index" not in n.lower() and not re.search(r"ex[-_x]?\d|^R\d+\.htm", n, re.I) and n not in gia]
            if cand:
                q = sec(base(r.adsh) + cand[0])
                rec["principale_accordo"] = leggi_documento(q.text)[2] if q is not None else None
                rec["principale_file"] = cand[0]
        with f.open("a") as h:
            h.write(json.dumps(rec) + "\n")
        if i % 200 == 0:
            print(i, len(g), flush=True)
    print("testi fatti")


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    for passo in sys.argv[1:]:
        {"cerca": cerca, "eventi": eventi, "societa": societa, "testi": testi}[passo]()
