"""Prova 221: ora di arrivo (acceptanceDateTime, data.sec.gov) dei depositi 8-K con una società dell'universo. Al massimo 1 richiesta al secondo.
Uso: python3 -m stock.ricerca.prova_221.ore"""
import glob, json, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.prova_190.scarica import UA

D = Path(__file__).resolve().parents[1] / "dati" / "p221"
S = requests.Session(); S.headers.update(UA); ultimo = [0.0]


def prendi(url):
    for t in range(6):
        time.sleep(max(0, 1.1 - (time.time() - ultimo[0]))); ultimo[0] = time.time()
        try: r = S.get(url, timeout=90)
        except requests.RequestException: time.sleep(20); continue
        if r.status_code == 200: return r.json()
        if r.status_code == 404: return None
        print("stato", r.status_code, url, flush=True); time.sleep(120 if r.status_code in (403, 429) else 8 * (t + 1))
    raise SystemExit("FERMA: la SEC non risponde per " + url)


def depositi():
    """Depositi 8-K (non 8-K/A) trovati dalla ricerca, uno per numero di accesso, con le società dell'universo."""
    r = pd.DataFrame([x for f in sorted(glob.glob(str(D / "ricerca" / "*.json"))) for x in json.loads(Path(f).read_text())])
    r = r[r.forma == "8-K"].sort_values(["acc", "tipo", "file"])
    d = r.drop_duplicates("acc")
    ck = set(pd.read_parquet(D / "universo.parquet", columns=["cik"]).cik.dropna().astype(int))
    d = d.assign(cik=d.ciks.map(lambda s: " ".join(str(int(c)) for c in s.split() if int(c) in ck)))
    return d[d.cik != ""].reset_index(drop=True)


if __name__ == "__main__":
    d = depositi(); note = {}
    gruppi = d.groupby(d.cik.str.split().str[0])
    for k, (cik, g) in enumerate(gruppi):
        servono = set(g.acc); j = prendi(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json")
        if j is None: continue
        blocchi = [j["filings"]["recent"]]
        altri = [f for f in j["filings"].get("files", []) if f["filingTo"] >= g.data.min() and f["filingFrom"] <= g.data.max()]
        while True:
            for b in blocchi:
                for a, t in zip(b["accessionNumber"], b["acceptanceDateTime"]):
                    if a in servono and t: note[a] = t; servono.discard(a)
            if not servono or not altri: break
            x = prendi("https://data.sec.gov/submissions/" + altri.pop()["name"]); blocchi = [x] if x is not None else []
        if k % 100 == 0: print("cik", k, "di", gruppi.ngroups, flush=True)
    d.assign(accettato=d.acc.map(note)).to_csv(D / "depositi.csv", index=False)
    print("FINITO depositi", len(d), "senza ora", int(d.acc.map(note).isna().sum()), flush=True)
