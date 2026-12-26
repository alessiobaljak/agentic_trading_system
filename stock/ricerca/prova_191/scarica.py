"""Prova 191: ricerca a testo pieno della SEC (8-K con «PDUFA» o «target action date», 2015-2024) e testo dei documenti trovati.
Uso: python3 -m stock.ricerca.prova_191.scarica elenco | testi      (circa una richiesta al secondo)"""
import gzip, html, json, re, sys, time
from pathlib import Path
import pandas as pd, requests

QUI = Path(__file__).parent; D = QUI.parent / "dati" / "p191"; T = D / "testi"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FRASI = ('"PDUFA"', '"target action date"')
_ultimo = [0.0]


def chiedi(url, **par):
    for k in range(6):
        time.sleep(max(0, 1.1 - (time.time() - _ultimo[0]))); _ultimo[0] = time.time()
        try:
            r = requests.get(url, params=par or None, headers=UA, timeout=60)
        except requests.RequestException:
            time.sleep(5 * (k + 1)); continue
        if r.status_code in (200, 404):
            return r
        time.sleep(10 * (k + 1))
    raise RuntimeError(f"richiesta fallita {url} {par}")


def elenco():
    righe = []
    for q in FRASI:
        for anno in range(2015, 2025):
            da = 0
            while True:
                j = chiedi("https://efts.sec.gov/LATEST/search-index", q=q, forms="8-K", dateRange="custom",
                           startdt=f"{anno}-01-01", enddt=f"{anno}-12-31", **({"from": da} if da else {})).json()
                h = j["hits"]["hits"]; tot = j["hits"]["total"]
                for x in h:
                    s = x["_source"]; acc, nome = x["_id"].split(":", 1)
                    righe.append({"frase": q.strip('"'), "acc": acc, "file": nome, "cik": int(s["ciks"][0]), "n_cik": len(s["ciks"]),
                                  "nome": s["display_names"][0], "forma": s["form"], "tipo": s.get("file_type"),
                                  "data_file": s["file_date"], "sic": (s.get("sics") or [""])[0]})
                da += len(h)
                if not h or da >= tot["value"]:
                    break
            assert da == tot["value"] and tot["relation"] == "eq", (q, anno, da, tot)
            print(q, anno, tot["value"], flush=True)
    d = pd.DataFrame(righe)
    assert d.data_file.max() <= "2024-12-31"
    d.to_csv(D / "trovati.csv", index=False)
    print("righe", len(d), "documenti", len(d.drop_duplicates(["acc", "file"])), "depositi", d.acc.nunique())


def pulisci(t: str) -> str:
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", t)
    t = re.sub(r"(?i)</(p|div|tr|li|h\d)>|<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</t[dh]>", " ", t)
    t = re.sub(r"(?s)<[^>]*>", "", t)
    t = html.unescape(t).replace("\xa0", " ").replace("\u200b", "")
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    return re.sub(r"\s*\n\s*", "\n", t).strip()


def testi():
    T.mkdir(parents=True, exist_ok=True)
    d = pd.read_csv(D / "trovati.csv").drop_duplicates(["acc", "file"])
    mancanti = []
    for k, x in enumerate(d.itertuples()):
        f = T / f"{x.acc}__{x.file}.txt.gz"
        if f.exists():
            continue
        r = chiedi(f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{x.acc.replace('-', '')}/{x.file}")
        if r.status_code != 200:
            mancanti.append((x.acc, x.file)); continue
        if x.file.lower().endswith(".pdf"):
            mancanti.append((x.acc, x.file)); continue
        r.encoding = r.encoding if r.encoding and r.encoding.lower() != "iso-8859-1" else "cp1252"
        with gzip.open(f, "wt", encoding="utf-8") as g:
            g.write(pulisci(r.text)[:600_000])
        if k % 200 == 0:
            print(k, "/", len(d), flush=True)
    pd.DataFrame(mancanti, columns=["acc", "file"]).to_csv(D / "non_letti.csv", index=False)
    print("FINITO; non letti", len(mancanti))


if __name__ == "__main__":
    {"elenco": elenco, "testi": testi}[sys.argv[1]]()
