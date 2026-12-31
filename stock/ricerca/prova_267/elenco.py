"""Prova 267, passo 1: elenco dei 424B3 con «subscription offering» e «community offering» (2016-2024) e depositi di ogni società.
Uso: python3 -m stock.ricerca.prova_267.elenco"""
import json, subprocess, time
from pathlib import Path
import pandas as pd, requests

D = Path(__file__).parents[1] / "dati" / "p267"; D.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
_u = [0.0]


def prendi(url, par=None):
    for k in range(10):
        time.sleep(max(0.0, 0.6 - (time.time() - _u[0]))); _u[0] = time.time()
        try:
            r = requests.get(url, params=par, headers=UA, timeout=90)
            if r.status_code == 200:
                return r
            if r.status_code == 404:
                return None
        except requests.RequestException:
            pass
        time.sleep(4 + 4 * k)
    raise RuntimeError("richiesta fallita " + url)


def cerca():
    R = []
    for anno in range(2016, 2025):
        da, tot = 0, None
        while tot is None or da < tot:
            h = prendi("https://efts.sec.gov/LATEST/search-index", {"q": '"subscription offering" "community offering"', "forms": "424B3", "dateRange": "custom",
                       "startdt": f"{anno}-01-01", "enddt": f"{anno}-12-31", "from": da}).json()["hits"]
            tot = h["total"]["value"]
            for x in h["hits"]:
                s = x["_source"]; acc, doc = x["_id"].split(":", 1)
                for i, c in enumerate(s["ciks"]):
                    R.append(dict(acc=acc, documento=doc, cik=int(c), nome=s["display_names"][i] if i < len(s["display_names"]) else "",
                                  data=s["file_date"], sic=",".join(s.get("sics") or []), depositanti=len(s["ciks"])))
            if not h["hits"]:
                break
            da += len(h["hits"])
        print(anno, tot, flush=True)
    d = pd.DataFrame(R).drop_duplicates(["acc", "documento", "cik"])
    d.to_csv(D / "trovati.csv", index=False)
    return d


def depositi(cik):
    f = D / f"sub_{cik}.json"
    if f.exists():
        return json.loads(f.read_text())
    j = prendi(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()
    pezzi = [j["filings"]["recent"]]
    for x in j["filings"].get("files", []):
        pezzi.append(prendi("https://data.sec.gov/submissions/" + x["name"]).json())
    campi = ["accessionNumber", "filingDate", "acceptanceDateTime", "form", "items", "primaryDocument"]
    out = dict(nome=j["name"], sic=j.get("sic"), tickers=j.get("tickers"), borse=j.get("exchanges"), vecchi=[x["name"] for x in j.get("formerNames", [])],
               depositi=[dict(zip(campi, v)) for p in pezzi for v in zip(*[p[c] for c in campi])])
    f.write_text(json.dumps(out))
    return out


def main():
    d = pd.read_csv(D / "trovati.csv") if (D / "trovati.csv").exists() else cerca()
    s = d.sort_values("data").drop_duplicates("cik")
    R = []
    for x in s.itertuples():
        j = depositi(x.cik)
        R.append(dict(cik=x.cik, nome=j["nome"], sic=j["sic"], prima=x.data, acc=x.acc, documento=x.documento, tickers=" ".join(j["tickers"] or []),
                      borse=" ".join(str(b) for b in (j["borse"] or [])), vecchi="; ".join(j["vecchi"])))
    e = pd.DataFrame(R)
    e.to_csv(D / "societa.csv", index=False)
    print("società", len(e), "sic", e.sic.astype(str).value_counts().to_dict())
    print(e.prima.str[:4].value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
