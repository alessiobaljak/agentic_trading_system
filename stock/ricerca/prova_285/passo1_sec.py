"""Prova 285, passo 1: quali eventi 5.06 scrivono «trust account», quando è arrivato il deposito e il testo del modulo principale.
SEC al massimo 1 richiesta ogni 2 secondi. Scrive in stock/ricerca/dati/p285/. Si può rilanciare: ciò che è già scaricato resta."""
import gzip, html, json, re, sys, time
from pathlib import Path
import pandas as pd, requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_285")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p285")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FTS = "https://efts.sec.gov/LATEST/search-index"
ULTIMA = [0.0]


def chiedi(url, params=None):
    """Risposta o None se la pagina non esiste (404)."""
    for giro in range(30):
        time.sleep(max(0, ULTIMA[0] + 2.0 - time.time()))
        try:
            r = requests.get(url, params=params, headers=UA, timeout=60)
        except requests.RequestException:
            ULTIMA[0] = time.time(); time.sleep(20); continue
        ULTIMA[0] = time.time()
        if r.status_code == 200:
            return r
        if r.status_code == 404:
            return None
        if r.status_code in (429, 403):
            print("SEC: troppe richieste, aspetto 10 minuti", r.status_code, flush=True); time.sleep(600); continue
        time.sleep(15)
    raise SystemExit("SEC non disponibile: " + url)


def trust(eventi):
    f = D / "trust.json"
    fatti = json.loads(f.read_text()) if f.exists() else {}
    for mese, g in eventi.groupby(eventi.data.dt.to_period("M")):
        k = str(mese)
        if k in fatti:
            continue
        ciks, da, trovati = ",".join(f"{c:010d}" for c in g.cik), 0, []
        while True:
            p = dict(q='"trust account"', forms="8-K", ciks=ciks, dateRange="custom", startdt=str(mese.start_time.date()), enddt=str(mese.end_time.date()))
            if da:
                p["from"] = da
            j = chiedi(FTS, p).json()
            h = j["hits"]
            for x in h["hits"]:
                s = x["_source"]
                for c in s["ciks"]:
                    trovati.append([int(c), s["file_date"], s["adsh"], s.get("form"), s.get("items"), x["_id"].split(":")[1], s.get("file_type")])
            da += 100
            if da >= h["total"]["value"] or not h["hits"]:
                break
        fatti[k] = trovati; f.write_text(json.dumps(fatti))
        print("trust", k, len(g), len(trovati), flush=True)
    return [x for v in fatti.values() for x in v]


def societa(cik):
    f = D / "sec" / f"{cik}.json.gz"
    if f.exists():
        return json.loads(gzip.decompress(f.read_bytes()))
    r = chiedi(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    j = r.json() if r is not None else {}
    fr = j.get("filings", {})
    blocchi = [fr.get("recent", {})]
    for extra in fr.get("files", []):
        if extra.get("filingTo", "9999") >= "2016-01-01" and extra.get("filingFrom", "") <= "2025-03-31":
            x = chiedi("https://data.sec.gov/submissions/" + extra["name"])
            blocchi.append(x.json() if x is not None else {})
    R = []
    for b in blocchi:
        n = len(b.get("accessionNumber", []))
        for i in range(n):
            if b["form"][i].startswith("8-K") and "2016-01-01" <= b["filingDate"][i] <= "2024-12-31":
                R.append([b["accessionNumber"][i], b["form"][i], b["filingDate"][i], b["acceptanceDateTime"][i], b["items"][i], b["primaryDocument"][i]])
    out = dict(nome=j.get("name"), sic=j.get("sic"), tickers=j.get("tickers"), borse=j.get("exchanges"), depositi=R)      # niente depositi dopo il 31/12/2024
    f.parent.mkdir(exist_ok=True); f.write_bytes(gzip.compress(json.dumps(out).encode()))
    return out


def testo(b):
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", b)
    t = html.unescape(re.sub(r"(?s)<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t.replace("\xa0", " "))


def main():
    D.mkdir(parents=True, exist_ok=True)
    e = pd.read_csv(QUI / "eventi_506.csv", parse_dates=["data"])
    assert e.data.max() <= pd.Timestamp("2024-12-31") and e.cik.is_unique
    T = trust(e)
    chiave = {(c, d.strftime("%Y-%m-%d")) for c, d in zip(e.cik, e.data)}
    hit = {}
    for c, d, adsh, form, items, nome_doc, tipo in T:
        if (c, d) in chiave and "5.06" in (items or []):
            hit.setdefault((c, d), set()).add(adsh)
    print("eventi", len(e), "con trust account", len(hit), flush=True)
    R = []
    scelti = [(c, d) for c, d in zip(e.cik, e.data.dt.strftime("%Y-%m-%d")) if (c, d) in hit]
    for n, (cik, data) in enumerate(scelti):
        s = societa(cik)
        x = [r for r in s["depositi"] if r[0] in hit[(cik, data)]]
        if not x:
            R.append(dict(cik=cik, data=data, adsh=sorted(hit[(cik, data)])[0], accettato="", doc="", nome=s["nome"])); continue
        x = sorted(x, key=lambda r: r[3])[0]
        R.append(dict(cik=cik, data=data, adsh=x[0], accettato=x[3], doc=x[5], nome=s["nome"], form=x[1], items=x[4], tickers="|".join(s["tickers"] or []), sic=s["sic"]))
        f = D / "doc" / f"{cik}.txt.gz"
        if x[5] and not f.exists():
            r = chiedi(f"https://www.sec.gov/Archives/edgar/data/{cik}/{x[0].replace('-', '')}/{x[5]}")
            f.parent.mkdir(exist_ok=True); f.write_bytes(gzip.compress(testo(r.text).encode()[:600_000] if r is not None else b""))
        if n % 25 == 0:
            print("moduli", n, len(scelti), flush=True)
            pd.DataFrame(R).to_csv(D / "eventi_trust.csv", index=False)
    pd.DataFrame(R).to_csv(D / "eventi_trust.csv", index=False)
    print("fatto", len(R), flush=True)


if __name__ == "__main__":
    main()
