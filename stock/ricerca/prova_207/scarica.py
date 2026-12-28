"""Prova 207: documenti della SEC (solo depositati entro il 31/12/2024) e prezzi giornalieri di Alpaca (dal giorno dell'8-K al 31/12/2024).
Uso: python3 -m stock.ricerca.prova_207.scarica documenti | prezzi"""
import gzip, json, re, sys, time
import requests
from stock.ricerca.prova_190.scarica import testo
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.prova_207.eventi import D
import pandas as pd

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}; DOC = D / "doc"; _u = [0.0]


def prendi(url):
    for k in range(6):
        a = 0.3 - (time.time() - _u[0])
        if a > 0: time.sleep(a)
        _u[0] = time.time()
        try: r = requests.get(url, headers=UA, timeout=90)
        except requests.RequestException: time.sleep(5); continue
        if r.status_code == 200: return r
        if r.status_code == 404: return None
        print("stato", r.status_code, url, flush=True); time.sleep(20 * (k + 1))
    return None


def depositi_societa(cik):
    """Tutti i depositi della società fino al 31/12/2024: modulo, data, numero, documento principale."""
    f = DOC / f"cik{cik}.csv"
    if f.exists(): return pd.read_csv(f, dtype=str, keep_default_na=False)
    j = prendi(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json").json()
    B = [j["filings"]["recent"]] + [prendi(f"https://data.sec.gov/submissions/{x['name']}").json() for x in j["filings"].get("files", []) if x["filingTo"] >= "2015-01-01" and x["filingFrom"] <= "2024-12-31"]
    d = pd.concat([pd.DataFrame({k: b[k] for k in ("form", "filingDate", "accessionNumber", "primaryDocument")}) for b in B])
    d = d[d.filingDate <= "2024-12-31"].assign(nome=j.get("name", ""), sic=j.get("sic") or "")
    d.to_csv(f, index=False); return d.astype(str)


def salva(url, f):
    if f.exists(): return
    r = prendi(url); t = "" if r is None else testo(r.content.decode("utf-8", "replace"))
    with gzip.open(f, "wt", encoding="utf-8") as g: g.write(t)


def documento(cik, acc, nome):
    """Documento principale e comunicati (EX-99) di un deposito."""
    base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}"
    salva(f"{base}/{nome}", DOC / f"{acc}.txt.gz")
    f = DOC / f"{acc}.ex.json"
    if not f.exists():
        r = prendi(f"{base}/{acc}-index.htm"); R = []
        if r is not None:
            for riga in re.findall(r"(?s)<tr[^>]*>(.*?)</tr>", r.text):
                m = re.search(r'href="([^"]+)"', riga)
                if m and re.search(r">EX-99[^<]*<", riga): R.append(m.group(1))
        f.write_text(json.dumps(R))
    for k, h in enumerate(json.loads(f.read_text())[:3]): salva("https://www.sec.gov" + h.replace("/ix?doc=", ""), DOC / f"{acc}.ex{k}.txt.gz")


def documenti():
    DOC.mkdir(parents=True, exist_ok=True); e = pd.read_csv(D / "eventi_base.csv", keep_default_na=False)
    for k, r in enumerate(e.itertuples()):
        d = depositi_societa(r.cik); x = d[d.accessionNumber == r.acc]
        documento(r.cik, r.acc, x.primaryDocument.iloc[0] if len(x) else "")
        if k % 20 == 0: print(k, flush=True)
    print("fatto")


BARRE = D / "barre"


def barre(s, inizio, aggiustamento, nome, asof=None):
    f = BARRE / nome
    if f.exists(): return
    R, tok = [], None
    while True:
        p = dict(symbols=s, timeframe="1Day", start=inizio, end="2024-12-31", limit=10000, adjustment=aggiustamento, feed="sip")
        if asof: p["asof"] = asof
        if tok: p["page_token"] = tok
        time.sleep(0.4)
        try: j = chiedi("v2/stocks/bars", p)
        except RuntimeError as e:
            print(s, str(e)[:100]); break
        R += [(x["t"][:10], x["o"], x["h"], x["l"], x["c"], x["v"]) for x in (j.get("bars") or {}).get(s, [])]; tok = j.get("next_page_token")
        if not tok: break
    d = pd.DataFrame(R, columns=["ora", "Open", "High", "Low", "Close", "Volume"])
    assert not len(d) or (d.ora.max() <= "2024-12-31" and d.ora.min() >= inizio)
    d.to_csv(f, index=False)


def prezzi():
    """Per evento: dal giorno dell'8-K. «oggi» = lo scaricatore della ricerca; «allora» = simbolo letto a 120 giorni dall'evento."""
    BARRE.mkdir(parents=True, exist_ok=True); e = pd.read_csv(D / "eventi_base.csv", keep_default_na=False); e = e[e.simbolo != ""]
    for r in e.itertuples():
        g = pd.Timestamp(r.accettato).normalize(); asof = str(min(g + pd.Timedelta(days=120), pd.Timestamp("2024-12-31")).date())
        for a in ("raw", "all"):
            barre(r.simbolo, str(g.date()), a, f"{r.acc}_{a}_oggi.csv.gz"); barre(r.simbolo, str(g.date()), a, f"{r.acc}_{a}_allora.csv.gz", asof)
    for s in ("IWM", "XOP"): barre(s, "2016-01-01", "all", f"{s}_all.csv.gz")
    print("fatto", len(e))


if __name__ == "__main__": {"documenti": documenti, "prezzi": prezzi}[sys.argv[1]]()
