"""Passo 2: legge la prima parte di ogni 424B5 delle societa candidate (fuori finanza, immobiliare, servizi pubblici) e riconosce i programmi di vendita a poco a poco.
Uso: testi.py 2019  (poi testi.py 2018, solo per le societa che nel 2019 hanno un programma). Riprende da dove si era fermato."""
import time, re, sys, html, json, urllib.request
from pathlib import Path
import pandas as pd

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
T = D / "p356" / "tmp"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
anno = int(sys.argv[1])
m = pd.read_parquet(T / "cand.parquet")
s = pd.read_csv(D / "sec_sic.csv").drop_duplicates("cik").set_index("cik").sic
m["sic"] = m.cik.map(s)
m = m[~(m.sic.between(6000, 6999) | m.sic.between(4900, 4999))]
out = T / "letti.jsonl"
fatti = {}
if out.exists():
    for x in out.read_text().splitlines():
        r = json.loads(x)
        fatti[r["file"]] = r
d = m[m.data.dt.year == anno]
if anno == 2018:
    con = {r["cik"] for r in fatti.values() if r["atm"] and r["data"].startswith("2019")}
    d = d[d.cik.isin(con)]
d = d.drop_duplicates("file").sort_values("data")
print("da leggere", int((~d.file.isin(fatti)).sum()), "su", len(d), flush=True)
TAG = re.compile(r"<[^>]+>")
with out.open("a") as w:
    n = 0
    for r in d.itertuples():
        if r.file in fatti:
            continue
        try:
            q = urllib.request.urlopen(urllib.request.Request("https://www.sec.gov/Archives/" + r.file, headers=UA), timeout=60)
            g = q.read(400_000).decode("latin-1")
        except Exception as e:
            print("errore", r.file, str(e)[:60], flush=True)
            time.sleep(10)
            continue
        t = re.sub(r"\s+", " ", html.unescape(TAG.sub(" ", g))).lower()
        cop = t[:25000]
        atm = bool(re.search(r"at[- ]the[- ]market", cop)) and bool(re.search(r"(sales|distribution) agreement", cop))
        az = "common stock" in cop[:8000]
        k = re.search(r"(?:aggregate (?:gross )?(?:offering|sales) (?:price|proceeds|amount) of (?:up to|not more than)|(?:offering price|sales price) of up to|of up to)\s*\$\s?([\d,\.]+)\s*(million|billion)?", cop)
        imp = None
        if k:
            try:
                imp = float(k.group(1).replace(",", "").rstrip(".")) * {"million": 1e6, "billion": 1e9, None: 1}[k.group(2)]
            except ValueError:
                pass
        w.write(json.dumps(dict(file=r.file, cik=int(r.cik), data=str(r.data.date()), col=str(r.col), atm=atm, azioni=az, importo=imp, inizio=cop[:900] if atm else "")) + "\n")
        w.flush()
        n += 1
        if n % 200 == 0:
            print(n, flush=True)
        time.sleep(1.8)
print("fatto")
