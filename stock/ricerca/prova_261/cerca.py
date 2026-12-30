"""Prova 261: ricerca a testo della SEC (moduli 8-K, frase delle regole) e testo dei documenti trovati. Meno di 2 richieste al secondo.
Uso: python3 -m stock.ricerca.prova_261.cerca  ->  dati/p261/trovati.csv e dati/p261/testi/"""
import gzip, html, re, time
from pathlib import Path
import pandas as pd, requests

D = Path(__file__).parents[1] / "dati" / "p261"; T = D / "testi"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FRASE = '"accelerated share repurchase"'
PERIODI = [("2015-10-01", "2015-12-31")] + [(f"{a}-{m1}", f"{a}-{m2}") for a in range(2016, 2025) for m1, m2 in (("01-01", "06-30"), ("07-01", "12-31"))]
_ultima = [0.0]


def chiedi(url, par=None, testo=False):
    for k in range(10):
        time.sleep(max(0.0, 0.6 - (time.time() - _ultima[0]))); _ultima[0] = time.time()
        try:
            r = requests.get(url, params=par, headers=UA, timeout=90)
            if r.status_code == 200:
                return r.text if testo else r.json()
            if r.status_code == 404 and testo:
                return ""
        except requests.RequestException:
            pass
        time.sleep(5 + 5 * k)
    raise RuntimeError(f"richiesta fallita: {url} {par}")


def pulisci(s):
    s = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", s)
    s = re.sub(r"(?i)</(p|div|tr|h\d|table|li)>|<br\s*/?>", "\n", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    s = html.unescape(s).replace("\xa0", " ").replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t\r]+", " ", s)).strip()


def cartella(cik, acc):
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/"


def cerca():
    R = []
    for da_, a_ in PERIODI:
        da, tot = 0, None
        while tot is None or da < tot:
            j = chiedi("https://efts.sec.gov/LATEST/search-index", {"q": FRASE, "forms": "8-K", "dateRange": "custom", "startdt": da_, "enddt": a_, "from": da})
            h = j["hits"]; tot = h["total"]["value"]
            if tot >= 10000:
                raise RuntimeError("oltre 10000 risultati: serve dividere")
            for x in h["hits"]:
                s = x["_source"]; acc, doc = x["_id"].split(":", 1)
                R.append(dict(acc=acc, documento=doc, cik=int(s["ciks"][0]), nome=s["display_names"][0], data=s["file_date"], form=s["form"],
                              tipo=s.get("file_type", ""), voci=",".join(s.get("items") or []), sic=",".join(s.get("sics") or [])))
            if not h["hits"]:
                break
            da += len(h["hits"])
    d = pd.DataFrame(R).drop_duplicates(["acc", "documento"])
    d.to_csv(D / "trovati.csv", index=False)
    print("documenti", len(d), "depositi", d.acc.nunique(), "società", d.cik.nunique())
    return d


def main():
    T.mkdir(parents=True, exist_ok=True)
    d = pd.read_csv(D / "trovati.csv") if (D / "trovati.csv").exists() else cerca()
    for n, x in enumerate(d.itertuples()):
        f = T / f"{x.acc}__{x.documento}.txt.gz"
        if f.exists():
            continue
        s = pulisci(chiedi(cartella(x.cik, x.acc) + x.documento, testo=True))
        with gzip.open(f, "wt", encoding="utf-8") as h:
            h.write(s)
        if n % 200 == 0:
            print(n, len(d), flush=True)
    print("fatto", len(d), flush=True)


if __name__ == "__main__":
    main()
