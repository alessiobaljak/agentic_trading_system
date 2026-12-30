"""8-K e 25-NSE (fino al 31/12/2024) di tutte le societa' di ogni accordo, da data.sec.gov/submissions. Ora di accettazione riportata a New York."""
import json, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.prova_247 import documenti as C
QUI = Path(__file__).parent; D = C.D
def ciks_di():
    """Per ogni accordo: tutte le societa' nominate nelle intestazioni e nell'episodio."""
    T = pd.read_csv(QUI / "accordi.csv", dtype={"acc": str}); E = pd.read_parquet(D / "episodi.parquet"); S = {json.loads(l)["i"]: json.loads(l) for l in (D / "segni.jsonl").open()}
    I = pd.read_parquet(D / "indice.parquet"); out = {}
    for r in T.itertuples():
        c = {int(r.file.split("/")[2])}
        if r.i < len(E): c |= {int(k) for k in E.ciks[r.i]}
        if r.i in S: c |= {s["cik"] for k in ("soggetto", "da_chi", "filer") for s in S[r.i][k]}
        acc = r.file.split("/")[-1][:-4]; c |= set(I[I.acc == acc].cik)
        out[r.i] = sorted(int(k) for k in c)
    return out
def prendi(url):
    for k in range(6):
        time.sleep(1.15)
        try: r = requests.get(url, headers=C.UA, timeout=60)
        except requests.RequestException: continue
        if r.status_code == 200: return r.json()
        if r.status_code == 404: return None
        time.sleep(20)
    raise SystemExit("SEC non risponde")
def main():
    F = D / "depositi.jsonl"; fatti = {json.loads(l)["cik"] for l in F.open()} if F.exists() else set(); tutti = sorted({k for v in ciks_di().values() for k in v})
    with F.open("a") as o:
        for cik in tutti:
            if cik in fatti: continue
            j = prendi(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
            if not j: o.write(json.dumps(dict(cik=cik, nome="", righe=[])) + "\n"); continue
            pezzi = [j["filings"]["recent"]] + [prendi("https://data.sec.gov/submissions/" + x["name"]) for x in j["filings"].get("files", []) if x["filingTo"] >= "2016-01-01" and x["filingFrom"] <= "2024-12-31"]
            R = []
            for p in pezzi:
                for acc, form, voci, t, doc in zip(p["accessionNumber"], p["form"], p["items"], p["acceptanceDateTime"], p["primaryDocument"]):
                    if form in ("8-K", "8-K/A", "25-NSE", "6-K", "15-12B", "15-12G") and "2015-12-01" <= t[:10] <= "2025-01-01":
                        ny = pd.Timestamp(t).tz_convert("America/New_York").strftime("%Y%m%d%H%M%S")
                        if ny[:8] <= "20241231": R.append((acc, form, voci, ny, doc))
            o.write(json.dumps(dict(cik=cik, nome=j.get("name", ""), sic=j.get("sic", ""), righe=R)) + "\n"); o.flush()
    print("fatto", len(tutti))
if __name__ == "__main__": main()
