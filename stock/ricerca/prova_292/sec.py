"""Passo 3: per ogni società candidata la storia dei depositi (data.sec.gov) e, se è una quotazione, il testo del 424B4 (e dell'ultimo S-1 se il 424B4 è dopo il giorno 1).
Una richiesta ogni 2 secondi in tutto. Riprende da dove si era fermato."""
import gzip, html, json, re, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.prova_292.candidati import finestra

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p292")
T = D / "testi"
UA = {"User-Agent": "ricerca-azioni contatto@example.com", "Accept-Encoding": "gzip, deflate"}
VEICOLI = {"6770", "6221", "6722", "6726", "6792"}
_ult = [0.0]


def prendi(url):
    for n in range(4):
        time.sleep(max(0, 2.05 - (time.time() - _ult[0]))); _ult[0] = time.time()
        try: r = requests.get(url, headers=UA, timeout=120)
        except requests.RequestException: time.sleep(10); continue
        if r.status_code == 200: return r.content
        if r.status_code == 404: return None
        time.sleep(30 * (n + 1))
    return None


def testo(b):
    s = b.decode("utf-8", "replace")
    s = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", s)
    s = re.sub(r"[\r\n\t]+", " ", s)
    s = re.sub(r"(?i)</(tr|p|div|h[1-6]|li)>|<br[^>]*>", "\n", s)
    s = re.sub(r"(?i)</t[dh]>", " | ", s)
    s = html.unescape(re.sub(r"<[^>]+>", "", s)).replace("\xa0", " ").replace("\u200b", "")
    s = re.sub(r"[ ]+", " ", s)
    return re.sub(r"\n[ |]*(?=\n)", "", s)


def storia(cik, d0):
    f = D / "storia" / f"{cik}.json"
    if f.exists(): return json.loads(f.read_text())
    b = prendi(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    if b is None: return None
    j = json.loads(b); R = []

    def aggiungi(x):
        R.extend(zip(x["form"], x["filingDate"], x["accessionNumber"], x.get("primaryDocument") or [""] * len(x["form"])))
    aggiungi(j["filings"]["recent"])
    limite = str((d0 + pd.Timedelta(5, "D")).date())
    for y in j["filings"].get("files", []):
        if y["filingFrom"] <= limite:
            z = prendi("https://data.sec.gov/submissions/" + y["name"])
            if z is None: return None
            aggiungi(json.loads(z))
    tieni = re.compile(r"^(10-K|10-Q|10-KT|20-F|F-1|40-F|N-2|S-1|S-11|424B4)")
    o = dict(cik=cik, nome=j.get("name", ""), sic=str(j.get("sic") or ""), simboli=j.get("tickers") or [], prima=[x["name"] for x in j.get("formerNames", [])],
             moduli=[r for r in R if tieni.match(r[0]) and r[1] <= "2024-12-31"])
    f.write_text(json.dumps(o)); return o


def esclusa(o, d0):
    """Motivo per cui non è una quotazione vera, o vuoto."""
    fino = str((d0 + pd.Timedelta(2, "D")).date()); g = str(d0.date())
    if any(m.startswith(("10-K", "10-Q")) and d < g for m, d, *_ in o["moduli"]): return "10-K o 10-Q prima"
    if any(m.startswith(("20-F", "F-1", "40-F")) and d <= fino for m, d, *_ in o["moduli"]): return "estera"
    if any(m.startswith("N-2") and d <= fino for m, d, *_ in o["moduli"]): return "fondo"
    if o["sic"] in VEICOLI or "acquisition" in o["nome"].lower(): return "veicolo, fondo o trust"
    if re.search(r"\btrust\b", o["nome"], re.I) and o["sic"] != "6798": return "veicolo, fondo o trust"
    return ""


def documento(cik, acc, doc):
    f = T / f"{acc}.txt.gz"
    if f.exists(): return True
    base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/"
    b = prendi(base + (doc or acc + ".txt"))
    if b is None: return False
    with gzip.open(f, "wt") as g: g.write(testo(b))
    return True


def main():
    T.mkdir(parents=True, exist_ok=True); (D / "storia").mkdir(exist_ok=True)
    c = pd.read_parquet(D / "coppie.parquet")
    d = pd.read_parquet(D.parent / "depositi_sec" / "depositi.parquet", columns=["cik", "form", "utc"]); primo = d[d.form.str.match(r"10-[KQ]")].groupby("cik").utc.min()
    s = pd.read_parquet(D.parent / "depositi_sec" / "societa.parquet").drop_duplicates("cik").set_index("cik").settore
    prec = primo.reindex(c.cik).to_numpy()
    c = c[~(pd.Series(prec, index=c.index).dt.normalize() < c.d0)]
    c = c[~(c.cik.map(s).isin(VEICOLI) | c.nome_sec.str.contains("Acquisition", case=False))]
    m = c[c.per_legame | c.per_nome]
    r = c[~c.col.isin(m.col) & ~c.cik.isin(m.cik)]
    q = pd.concat([m, r]).sort_values(["cik", "d0"])
    print("società da guardare", q.cik.nunique(), "legate", m.cik.nunique(), flush=True)
    for n, (cik, x) in enumerate(q.groupby("cik")):
        cik = int(cik); o = storia(cik, x.d0.max())
        if o is None: print("senza storia", cik, flush=True); continue
        for d0 in sorted(x.d0.unique()):
            d0 = pd.Timestamp(d0)
            if esclusa(o, d0): continue
            da, a = (str(x.date()) for x in finestra(d0)); g = str(d0.date())
            fin = sorted([z for z in o["moduli"] if z[0] == "424B4" and da <= z[1] <= a], key=lambda z: z[1])
            if not fin: continue
            documento(cik, fin[0][2], fin[0][3])
            if fin[0][1] > g:
                prima = sorted([z for z in o["moduli"] if z[0] in ("S-1", "S-1/A", "S-11", "S-11/A") and z[1] <= g], key=lambda z: (z[1], z[2]))
                if prima: documento(cik, prima[-1][2], prima[-1][3])
        if n % 100 == 0: print(n, "testi", len(list(T.glob("*.gz"))), flush=True)
    print("FINE", len(list(T.glob("*.gz"))), flush=True)


if __name__ == "__main__":
    main()
